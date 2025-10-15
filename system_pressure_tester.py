#!/usr/bin/env python3
"""
SYSTEM PRESSURE TESTER v1.3
- End-to-end stress test + Smart Prop Validation Layer
- Catches silent failures, trap props, bad data, and logic leaks
- Produces a CSV report + terminal summary + nonzero exit on criticals

USAGE:
  python system_pressure_tester.py --mode mock            # run with built-in mock props (safe)
  python system_pressure_tester.py --mode live            # use your adapter integration
  python system_pressure_tester.py --mode live --fail-on-yellow

INTEGRATION:
- Implement SystemAdapter with your actual functions:
    - fetch_live_props()
    - predict(props)
    - build_parlays(picks)
- Or keep --mode mock to test the tester itself first.

OUTPUT:
- ./pressure_test_report.csv
- process exit code: 0 on PASS, 1 on BLOCK, 2 on YELLOW (if --fail-on-yellow)
"""

from __future__ import annotations
import argparse, csv, math, random, statistics, sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

# ---------- Data Models

@dataclass
class Prop:
    player: str
    team: str
    opponent: str
    league: str
    prop_type: str       # e.g., "REC", "REC_YDS", "RUSH_YDS", "PASS_TDS", "PTS"
    line: float
    market: str          # e.g., "PrizePicks"
    date: str            # ISO date of slate
    meta: Dict[str, Any] = field(default_factory=dict)  # arbitrary (snap%, routes, injury ctx, etc.)

@dataclass
class Prediction:
    player: str
    prop_type: str
    pick: str            # "over" | "under"
    confidence: float    # 0-100
    projection: Optional[float] = None
    edge: Optional[float] = None  # projection - line (signed)
    notes: str = ""

@dataclass
class ValidationFlag:
    code: str            # e.g., "DNP_LAST_GAME", "LOW_SNAP_TRAP"
    severity: str        # "BLOCK" | "YELLOW"
    reason: str

@dataclass
class ValidatedPick:
    prop: Prop
    pred: Prediction
    flags: List[ValidationFlag] = field(default_factory=list)

    @property
    def status(self) -> str:
        # Highest severity governs status
        if any(f.severity == "BLOCK" for f in self.flags):
            return "BLOCK"
        if any(f.severity == "YELLOW" for f in self.flags):
            return "YELLOW"
        return "PASS"

# ---------- Config (tweak freely)

DEFAULT_RULES = {
    # If player DNP last game → BLOCK
    "block_on_dnp_last_game": True,

    # Snap% + low line traps (e.g., 1.5 receptions for TE3 with 12% snaps)
    "low_snap_threshold_pct": 30.0,          # below → risky
    "low_line_threshold_rec": 2.0,           # reception lines <= this + low snaps → YELLOW/BLOCK
    "low_snap_low_line_severity": "BLOCK",   # "YELLOW" or "BLOCK"

    # Recent form
    "min_recent_games_considered": 3,
    "recent_hit_rate_yellow": 0.35,          # < 35% over last N games → YELLOW
    "recent_hit_rate_block": 0.20,           # < 20% over last N games → BLOCK

    # Depth chart traps
    "depth_chart_block_rank": 3,             # rank >= 3 (TE3/RB3/WR4) with low routes → BLOCK if low routes
    "low_routes_threshold_pct": 25.0,

    # Injury dependency (only hit when starter out)
    "injury_dependency_blocks": True,

    # Sample size
    "min_games_for_confidence": 3,           # fewer than → YELLOW

    # Volatility (coefficient of variation on targets/attempts)
    "volatility_cv_yellow": 1.0,             # stdev/mean >= 1 → YELLOW
    "volatility_cv_block": 2.0,              # stdev/mean >= 2 → BLOCK

    # Projection sanity vs line
    "min_abs_edge_for_confidence": 0.25,     # abs(edge) < → YELLOW
}

# ---------- Smart Prop Validator

class SmartValidator:
    def __init__(self, rules: Dict[str, Any] = None):
        self.rules = {**DEFAULT_RULES, **(rules or {})}

    def validate(self, prop: Prop, pred: Prediction) -> List[ValidationFlag]:
        flags: List[ValidationFlag] = []
        m = prop.meta or {}

        # 1) DNP last game → BLOCK
        if self.rules["block_on_dnp_last_game"] and m.get("dnp_last_game") is True:
            flags.append(ValidationFlag(
                code="DNP_LAST_GAME",
                severity="BLOCK",
                reason=f"{prop.player} did not play last game."
            ))

        # 2) Low snap% + tiny reception line → trap
        snap = m.get("last_game_snap_pct")
        if snap is not None and prop.prop_type == "REC" and prop.line <= self.rules["low_line_threshold_rec"]:
            if snap < self.rules["low_snap_threshold_pct"]:
                flags.append(ValidationFlag(
                    code="LOW_SNAP_LOW_LINE_TRAP",
                    severity=self.rules["low_snap_low_line_severity"],
                    reason=f"Low snaps ({snap:.1f}%) with {prop.line} REC line → trap pattern."
                ))

        # 3) Recent hit-rate on this prop (last N)
        last_n = max(int(m.get("recent_games_count", 0)), self.rules["min_recent_games_considered"])
        over_hits = m.get("recent_over_hits")  # count
        if over_hits is not None and last_n > 0 and pred.pick in ("over", "under"):
            # For under, invert the perspective if we only have "over hits"
            if pred.pick == "over":
                hit_rate = over_hits / last_n
            else:
                # Under hit-rate ≈ 1 - over hit-rate
                hit_rate = 1.0 - (over_hits / last_n)

            if hit_rate < self.rules["recent_hit_rate_block"]:
                flags.append(ValidationFlag(
                    code="RECENT_FORM_TERRIBLE",
                    severity="BLOCK",
                    reason=f"Recent hit-rate {hit_rate:.0%} over last {last_n} → BLOCK."
                ))
            elif hit_rate < self.rules["recent_hit_rate_yellow"]:
                flags.append(ValidationFlag(
                    code="RECENT_FORM_WEAK",
                    severity="YELLOW",
                    reason=f"Recent hit-rate {hit_rate:.0%} over last {last_n} → caution."
                ))

        # 4) Depth chart + routes → trap
        depth = m.get("depth_chart_rank")
        routes = m.get("last_game_routes_pct")
        if depth is not None and routes is not None:
            if depth >= self.rules["depth_chart_block_rank"] and routes < self.rules["low_routes_threshold_pct"]:
                flags.append(ValidationFlag(
                    code="DEPTH_CHART_TRAP",
                    severity="BLOCK",
                    reason=f"Depth rank {depth} with {routes:.1f}% routes → trap."
                ))

        # 5) Injury dependency
        if self.rules["injury_dependency_blocks"] and m.get("only_hits_when_starter_out") is True:
            flags.append(ValidationFlag(
                code="INJURY_DEPENDENCY",
                severity="BLOCK",
                reason="Performance depends on teammate injury status."
            ))

        # 6) Sample size
        games = m.get("games_played_last5")
        if games is not None and games < self.rules["min_games_for_confidence"]:
            flags.append(ValidationFlag(
                code="LOW_SAMPLE_SIZE",
                severity="YELLOW",
                reason=f"Only {games} recent games → low sample."
            ))

        # 7) Volatility on usage (targets/attempts)
        usage = m.get("recent_usage")  # list of ints (e.g., targets)
        if isinstance(usage, list) and len(usage) >= 3:
            mean = statistics.mean(usage)
            stdev = statistics.pstdev(usage)
            if mean > 0:
                cv = stdev / mean
                if cv >= self.rules["volatility_cv_block"]:
                    flags.append(ValidationFlag(
                        code="VOLATILITY_EXTREME",
                        severity="BLOCK",
                        reason=f"Usage volatility high (CV={cv:.2f})."
                    ))
                elif cv >= self.rules["volatility_cv_yellow"]:
                    flags.append(ValidationFlag(
                        code="VOLATILITY_HIGH",
                        severity="YELLOW",
                        reason=f"Usage volatility elevated (CV={cv:.2f})."
                    ))

        # 8) Projection sanity vs line
        if pred.projection is not None and prop.line is not None and pred.pick in ("over", "under"):
            edge = pred.projection - prop.line
            abs_edge = abs(edge)
            if abs_edge < self.rules["min_abs_edge_for_confidence"]:
                flags.append(ValidationFlag(
                    code="THIN_EDGE",
                    severity="YELLOW",
                    reason=f"Thin edge ({edge:+.2f}) vs line."
                ))

        return flags

# ---------- System Adapter (wire your real system here)

class SystemAdapter:
    """
    Replace the mock implementations with imports from your system, e.g.:
        from greenbook.collectors import prizepicks
        from greenbook.models import venice_client
        from greenbook.parlays import builder
    And then implement the methods below.
    """
    def fetch_live_props(self) -> List[Prop]:
        raise NotImplementedError("Wire your live prop fetcher here.")

    def predict(self, props: List[Prop]) -> List[Prediction]:
        raise NotImplementedError("Wire your prediction layer here.")

    def build_parlays(self, picks: List[ValidatedPick]) -> Dict[str, Any]:
        """
        Return structure like:
          {
            "parlays": [ {"legs":[(player, prop_type, pick)], "ok": True, "reason": ""}, ... ],
            "issues": ["duplicate leg found", ...]
          }
        """
        raise NotImplementedError("Wire your parlay builder here.")

# ---------- Mock Mode (safe, includes intentional traps like John Bates)

class MockAdapter(SystemAdapter):
    def fetch_live_props(self) -> List[Prop]:
        # Intentionally includes a trap: backup TE with 1.5 REC, DNP last game
        return [
            Prop(
                player="John Bates",
                team="WAS",
                opponent="DAL",
                league="NFL",
                prop_type="REC",
                line=1.5,
                market="PrizePicks",
                date="2025-10-15",
                meta=dict(
                    dnp_last_game=True,
                    last_game_snap_pct=18.0,
                    last_game_routes_pct=12.0,
                    depth_chart_rank=3,
                    games_played_last5=2,
                    recent_over_hits=0,
                    recent_games_count=2,
                    recent_usage=[0, 1],
                    only_hits_when_starter_out=True
                )
            ),
            Prop(
                player="Starter WR1",
                team="KC",
                opponent="BUF",
                league="NFL",
                prop_type="REC",
                line=5.5,
                market="PrizePicks",
                date="2025-10-15",
                meta=dict(
                    dnp_last_game=False,
                    last_game_snap_pct=86.0,
                    last_game_routes_pct=92.0,
                    depth_chart_rank=1,
                    games_played_last5=5,
                    recent_over_hits=4,
                    recent_games_count=5,
                    recent_usage=[10, 8, 11, 9, 12]
                )
            ),
            Prop(
                player="Boom/Bust WR3",
                team="MIA",
                opponent="NYJ",
                league="NFL",
                prop_type="REC",
                line=3.5,
                market="PrizePicks",
                date="2025-10-15",
                meta=dict(
                    dnp_last_game=False,
                    last_game_snap_pct=54.0,
                    last_game_routes_pct=48.0,
                    depth_chart_rank=3,
                    games_played_last5=5,
                    recent_over_hits=2,
                    recent_games_count=5,
                    recent_usage=[2, 9, 1, 7, 0]
                )
            ),
        ]

    def predict(self, props: List[Prop]) -> List[Prediction]:
        preds = []
        for p in props:
            # naive mock projection logic
            base = {
                "REC": 2.3 if p.player == "John Bates" else (6.2 if "WR1" in p.player else 3.6)
            }[p.prop_type]
            edge = base - p.line
            pick = "over" if edge >= 0 else "under"
            confidence = min(95.0, max(5.0, 50.0 + edge * 20.0))
            preds.append(Prediction(
                player=p.player,
                prop_type=p.prop_type,
                pick=pick,
                confidence=confidence,
                projection=base,
                edge=edge,
                notes="mock"
            ))
        return preds

    def build_parlays(self, picks: List[ValidatedPick]) -> Dict[str, Any]:
        issues = []
        # Simple dupe/correlation check: no same player + prop_type twice
        seen = set()
        parlays = []
        legs = []
        for v in picks:
            key = (v.prop.player, v.prop.prop_type)
            if key in seen:
                issues.append(f"Duplicate leg detected for {key}")
            else:
                seen.add(key)
                if v.status == "PASS":
                    legs.append((v.prop.player, v.prop.prop_type, v.pred.pick))
        # make a few 3-leg parlays if enough PASS legs
        if len(legs) >= 3:
            random.shuffle(legs)
            for i in range(0, min(len(legs), 9), 3):
                chunk = legs[i:i+3]
                if len(chunk) == 3:
                    parlays.append({"legs": chunk, "ok": True, "reason": ""})
        else:
            issues.append("Insufficient PASS legs to form parlays.")
        return {"parlays": parlays, "issues": issues}

# ---------- Pressure Tester Orchestration

class PressureTester:
    def __init__(self, adapter: SystemAdapter, rules: Dict[str, Any], fail_on_yellow: bool = False):
        self.adapter = adapter
        self.validator = SmartValidator(rules)
        self.fail_on_yellow = fail_on_yellow

    def run(self) -> int:
        props = self.adapter.fetch_live_props()
        if not props:
            print("❌ No props fetched.", file=sys.stderr)
            return 1

        preds = self.adapter.predict(props)
        pred_map = {(p.player, p.prop_type): p for p in preds}

        validated: List[ValidatedPick] = []
        for prop in props:
            pred = pred_map.get((prop.player, prop.prop_type))
            if pred is None:
                vp = ValidatedPick(prop=prop, pred=Prediction(prop.player, prop.prop_type, "under", 0.0))
                vp.flags.append(ValidationFlag("NO_PREDICTION", "BLOCK", "No prediction produced."))
                validated.append(vp)
                continue
            flags = self.validator.validate(prop, pred)
            validated.append(ValidatedPick(prop=prop, pred=pred, flags=flags))

        self._write_report(validated)
        self._print_summary(validated)

        # Push through parlay builder to ensure downstream logic respects flags
        build = self.adapter.build_parlays(validated)
        self._print_parlay_results(build)

        # Exit codes
        has_block = any(v.status == "BLOCK" for v in validated)
        has_yellow = any(v.status == "YELLOW" for v in validated)
        if has_block:
            return 1
        if self.fail_on_yellow and has_yellow:
            return 2
        return 0

    def _write_report(self, validated: List[ValidatedPick], path: str = "pressure_test_report.csv") -> None:
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([
                "date","league","market","player","team","opponent","prop_type","line",
                "pick","confidence","projection","edge","status","flags"
            ])
            for v in validated:
                w.writerow([
                    v.prop.date, v.prop.league, v.prop.market, v.prop.player, v.prop.team, v.prop.opponent,
                    v.prop.prop_type, v.prop.line, v.pred.pick, f"{v.pred.confidence:.1f}",
                    f"{v.pred.projection:.2f}" if v.pred.projection is not None else "",
                    f"{v.pred.edge:.2f}" if v.pred.edge is not None else "",
                    v.status,
                    ";".join(f"{fl.severity}:{fl.code}" for fl in v.flags) or ""
                ])

    def _print_summary(self, validated: List[ValidatedPick]) -> None:
        total = len(validated)
        passes = sum(1 for v in validated if v.status == "PASS")
        yellows = sum(1 for v in validated if v.status == "YELLOW")
        blocks = sum(1 for v in validated if v.status == "BLOCK")

        print("\n===== SYSTEM PRESSURE TEST SUMMARY =====")
        print(f"Total reviewed: {total} | ✅ PASS: {passes} | ⚠️  YELLOW: {yellows} | 🛑 BLOCK: {blocks}\n")

        # Show top flags preview
        for v in validated:
            if v.flags:
                print(f"- {v.prop.player} {v.prop.prop_type} {v.prop.line}: {v.status}")
                for fl in v.flags:
                    print(f"    · [{fl.severity}] {fl.code} — {fl.reason}")
        print("========================================\n")

    def _print_parlay_results(self, build: Dict[str, Any]) -> None:
        issues = build.get("issues", [])
        parlays = build.get("parlays", [])
        if issues:
            print("Parlay Builder Issues:")
            for i in issues:
                print(f"  - {i}")
        if parlays:
            print("\nSample Parlays (PASS-only legs):")
            for i, p in enumerate(parlays[:5], 1):
                legs = " | ".join([f"{pl} {pt} {pk}" for (pl, pt, pk) in p["legs"]])
                print(f"  {i}. {legs}")
        print()

# ---------- CLI

def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["mock","live"], default="mock", help="Data source: mock or live adapter")
    ap.add_argument("--fail-on-yellow", action="store_true", help="Exit with code 2 if any YELLOW flags exist")
    return ap.parse_args()

def main():
    args = parse_args()
    rules = DEFAULT_RULES  # could load from yaml if desired
    adapter: SystemAdapter
    if args.mode == "mock":
        adapter = MockAdapter()
    else:
        adapter = SystemAdapter()  # replace with your concrete adapter impl
    tester = PressureTester(adapter, rules, fail_on_yellow=args.fail_on_yellow)
    code = tester.run()
    if code == 0:
        print("✅ PRESSURE TEST: PASS")
    elif code == 1:
        print("🛑 PRESSURE TEST: BLOCK issues found (see report).", file=sys.stderr)
    elif code == 2:
        print("⚠️  PRESSURE TEST: YELLOW flags present (strict mode).", file=sys.stderr)
    sys.exit(code)

if __name__ == "__main__":
    main()
