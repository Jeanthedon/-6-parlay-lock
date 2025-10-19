#!/usr/bin/env python3
"""
NFL Parlay Orchestrator
Connects model outputs → nfl_parlay_core → ranked parlays → logging
"""
import argparse
import json
import time
import sqlite3
from pathlib import Path
from typing import List, Dict
from nfl_parlay_core import NFLProp, Config, Builder, sibylla_nfl

# --- Stat normalization so your model keys match our constants ---
STAT_MAP = {
    "pass_yds": "PASS_YDS",
    "pass_yards": "PASS_YDS",
    "passatts": "PASS_ATTS",
    "pass_att": "PASS_ATTS",
    "rush_yds": "RUSH_YDS",
    "rush_yards": "RUSH_YDS",
    "rush_att": "RUSH_ATTS",
    "rushing_attempts": "RUSH_ATTS",
    "rec_yds": "REC_YDS",
    "receiving_yards": "REC_YDS",
    "rec": "REC",
    "receptions": "REC",
    "rec_tds": "REC_TDS",
    "rush_tds": "RUSH_TDS",
    "pass_tds": "PASS_TDS",
    "long_rec": "LONG_REC",
    "long_rush": "LONG_RUSH"
}


def norm_stat(s: str) -> str:
    """Normalize stat name to STABILITY dict format"""
    return STAT_MAP.get(s.lower(), s.upper())


# --- Convert model outputs -> NFLProp objects (with context) ---
def props_to_nfl_format(model_outputs: List[Dict]) -> List[NFLProp]:
    """Convert raw model predictions to NFLProp objects"""
    props = []
    for o in model_outputs:
        props.append(NFLProp(
            prop_id=o["id"],
            week=o["week"],
            player=o["player_name"],
            position=o["position"].upper(),
            team=o["team_abbr"].upper(),
            opponent=o["opp_abbr"].upper(),
            game_id=f'{o["opp_abbr"].upper()}@{o["team_abbr"].upper()}_{o["game_date"]}',
            stat_type=norm_stat(o["stat"]),
            line=float(o["line"]),
            decision=str(o["decision"]).upper(),   # "OVER"/"UNDER"
            confidence=float(o["confidence"]),
            edge=float(o["projected"]) - float(o["line"]),
            book=o.get("sportsbook", ""),
            ts=time.time(),
            is_dome=o.get("is_dome", False),
            wind_mph=float(o.get("wind_speed", 0.0)),
            vegas_spread=float(o.get("spread", 0.0)),
            vegas_total=float(o.get("total", 44.5)),
            injury_tag=o.get("injury_status", "NONE").upper(),
            pace_tag=o.get("pace", "avg")
        ))
    return props


# --- Minimal result logger (SQLite) ---
def log_to_db(parlay_dict: Dict, db_path="parlays.sqlite"):
    """Log parlay to SQLite for later analysis"""
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("""
      CREATE TABLE IF NOT EXISTS parlay_logs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts INTEGER,
        legs INTEGER,
        score REAL, ev REAL, hit_prob REAL,
        total_conf REAL, total_edge REAL, corr_penalty REAL,
        payout REAL,
        payload_json TEXT
      )
    """)
    cur.execute("""
      INSERT INTO parlay_logs(ts, legs, score, ev, hit_prob, total_conf, total_edge, corr_penalty, payout, payload_json)
      VALUES(?,?,?,?,?,?,?,?,?,?)
    """, (
        int(time.time()), parlay_dict["legs"], parlay_dict["score"], parlay_dict["ev"],
        parlay_dict.get("predicted_hit_prob", 0.0), parlay_dict["total_confidence"], parlay_dict["total_edge"],
        parlay_dict["corr_penalty"], parlay_dict["payout"], json.dumps(parlay_dict)
    ))
    con.commit()
    con.close()


# --- Pretty printer (you can swap in your format_parlay_output) ---
def format_parlay_output(parlays: Dict[int, List]) -> str:
    """Format parlays for terminal display"""
    out = []
    for k in sorted(parlays.keys()):
        if not parlays[k]:
            continue
        out += [f"\n{'='*60}", f"TOP {k}-LEG PARLAYS", f"{'='*60}"]
        for i, p in enumerate(parlays[k][:3], 1):
            out.append(f"\n#{i} | Score {p.score:.3f} | EV {p.ev:.3f} | Payout {p.payout}x")
            out.append(f"Conf {p.total_conf:.1f}% | Edge {p.total_edge:.2f} | Corr {p.corr_penalty:.2f}")
            for leg in p.legs:
                mark = {"ANCHOR": "⚓", "SKILL": "⭐", "TRIGGER": "🎯"}.get(leg.role, "")
                out.append(f"  {mark} {leg.player} ({leg.position}-{leg.team}) {leg.stat_type} {leg.decision} {leg.line} "
                           f"[{leg.confidence:.1f}% | {leg.edge:+.1f}]")
            if p.notes.get("hit_prob") is not None:
                out.append(f"  → Hit Prob: {p.notes['hit_prob']*100:.2f}%")
    return "\n".join(out)


def track_results_struct(p) -> Dict:
    """Convert parlay to dict for logging"""
    return {
        "legs": len(p.legs),
        "score": p.score,
        "ev": p.ev,
        "predicted_hit_prob": p.notes.get("hit_prob", 0.0),
        "total_confidence": p.total_conf,
        "total_edge": p.total_edge,
        "corr_penalty": p.corr_penalty,
        "payout": p.payout,
        "props": [{"player": L.player, "stat": L.stat_type, "line": L.line,
                   "decision": L.decision, "confidence": L.confidence, "edge": L.edge} for L in p.legs]
    }


def main():
    ap = argparse.ArgumentParser(description="NFL Parlay Orchestrator - Model outputs → Ranked parlays")
    ap.add_argument("--inputs", type=Path, required=True, help="Path to model_outputs.json")
    ap.add_argument("--min-conf", type=float, default=85.0, help="Minimum confidence threshold")
    ap.add_argument("--min-edge", type=float, default=1.0, help="Minimum edge threshold")
    ap.add_argument("--legs", type=str, default="3,6", help="Comma-separated leg counts (e.g., 3,6)")
    ap.add_argument("--allow-td", action="store_true", help="Include TD props")
    ap.add_argument("--allow-long", action="store_true", help="Include LONG props")
    ap.add_argument("--db", type=str, default="parlays.sqlite", help="SQLite database path")
    args = ap.parse_args()

    legs_tuple = tuple(int(x) for x in args.legs.split(","))
    cfg = Config(
        min_confidence=args.min_conf,
        min_edge_abs=args.min_edge,
        max_pair_corr=0.85,
        max_same_team=1,
        max_same_game=1,
        max_same_player=1,
        legs_options=legs_tuple,
        payouts={3: 5.0, 4: 10.0, 5: 20.0, 6: 25.0},
        allow_td_props=args.allow_td,
        allow_long_props=args.allow_long,
        sibylla_hook=sibylla_nfl  # or sibylla_nfl_enhanced if you defined it
    )

    print(f"\n{'='*60}")
    print(f"NFL PARLAY ORCHESTRATOR")
    print(f"{'='*60}")
    print(f"Input: {args.inputs}")
    print(f"Filters: conf≥{args.min_conf}%, edge≥{args.min_edge}")
    print(f"Legs: {legs_tuple}")
    print(f"TD props: {'✅' if args.allow_td else '❌'}")
    print(f"LONG props: {'✅' if args.allow_long else '❌'}")
    print(f"{'='*60}\n")

    builder = Builder(cfg)
    data = json.loads(Path(args.inputs).read_text())
    print(f"📥 Loaded {len(data)} model outputs")

    props = props_to_nfl_format(data)
    print(f"🔧 Converted to {len(props)} NFLProp objects")

    parlays = builder.build(props)

    total_parlays = sum(len(v) for v in parlays.values())
    print(f"🎯 Generated {total_parlays} parlays across {len(parlays)} leg counts\n")

    print(format_parlay_output(parlays))

    # Log the #1 of each leg count for learning
    logged = 0
    for L, plist in parlays.items():
        if not plist:
            continue
        row = track_results_struct(plist[0])
        log_to_db(row, db_path=args.db)
        logged += 1

    print(f"\n\n{'='*60}")
    print(f"✅ Logged {logged} top parlays to {args.db}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
