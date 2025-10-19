# nfl_parlay_core.py
# NFL-focused parlay selector + builder with correlation guards and EV scoring
from dataclasses import dataclass, field
from typing import List, Dict, Callable, Tuple
from itertools import combinations
from collections import defaultdict
import math
import time

# ------------------ Data Models ------------------ #
@dataclass(frozen=True)
class NFLProp:
    prop_id: str
    week: int
    player: str
    position: str          # "QB","RB","WR","TE","K","DEF" (use the four main for props)
    team: str              # e.g., "KC"
    opponent: str          # e.g., "BUF"
    game_id: str           # e.g., "BUF@KC_2025-10-19"
    stat_type: str         # e.g., "PASS_YDS","PASS_ATTS","RUSH_YDS","RUSH_ATTS","REC_YDS","REC","PASS_TDS","REC_TDS","RUSH_TDS","LONG_REC","LONG_RUSH"
    line: float
    decision: str          # "OVER" | "UNDER"
    confidence: float      # 0..100 (model posterior or calibrated)
    edge: float            # model_proj - line (signed)
    book: str              # "PrizePicks","Underdog",...
    ts: float              # unix time scraped

    # Optional context (Sibylla can use)
    is_dome: bool = False
    wind_mph: float = 0.0
    vegas_spread: float = 0.0      # team spread (negative = favored)
    vegas_total: float = 44.5
    injury_tag: str = ""           # "OUT","Q","PB","NONE"
    pace_tag: str = ""             # "fast","avg","slow"
    role: str = ""                 # assigned: "ANCHOR"|"SKILL"|"TRIGGER"

@dataclass
class Parlay:
    legs: List[NFLProp]
    score: float
    total_conf: float
    total_edge: float
    corr_penalty: float
    ev: float
    payout: float
    notes: Dict[str, float] = field(default_factory=dict)

@dataclass
class Config:
    # hard filters
    min_confidence: float = 84.0
    min_edge_abs: float = 0.6
    # structure/correlation
    max_pair_corr: float = 1.0
    max_same_team: int = 1
    max_same_game: int = 1
    max_same_player: int = 1
    prefer_different_stat: bool = True
    legs_options: Tuple[int, ...] = (3, 6)
    allow_td_props: bool = True       # set False to exclude high-volatility TD props entirely
    allow_long_props: bool = False    # usually too volatile for core builds
    allow_mixed_positions: bool = True
    # payouts (PrizePicks typical)
    payouts: Dict[int, float] = None
    # hook: (candidates, current_combo) -> reordered/filtered candidates
    sibylla_hook: Callable[[List[NFLProp], List[NFLProp]], List[NFLProp]] = None

    def __post_init__(self):
        if self.payouts is None:
            self.payouts = {3: 5.0, 6: 25.0}

# Stability weights by prop type (1.0 = most stable)
STABILITY = {
    "PASS_ATTS": 0.90, "REC": 0.88, "RUSH_ATTS": 0.86,
    "PASS_YDS": 0.80, "REC_YDS": 0.78, "RUSH_YDS": 0.76,
    "PASS_TDS": 0.55, "REC_TDS": 0.50, "RUSH_TDS": 0.50,
    "LONG_REC": 0.35, "LONG_RUSH": 0.35
}

TD_TYPES   = {"PASS_TDS","REC_TDS","RUSH_TDS"}
LONG_TYPES = {"LONG_REC","LONG_RUSH"}

# ------------------ Logic ------------------ #
class Logic:
    @staticmethod
    def _exclude_volatility(p: NFLProp, cfg: Config) -> bool:
        if p.stat_type in TD_TYPES and not cfg.allow_td_props:
            return True
        if p.stat_type in LONG_TYPES and not cfg.allow_long_props:
            return True
        return False

    @staticmethod
    def validate_props(props: List[NFLProp], cfg: Config) -> List[NFLProp]:
        out = []
        seen = set()
        for p in props:
            if Logic._exclude_volatility(p, cfg): 
                continue
            key = (p.prop_id, p.decision)
            if key in seen: 
                continue
            seen.add(key)
            if p.confidence < cfg.min_confidence: 
                continue
            if abs(p.edge) < cfg.min_edge_abs: 
                continue
            out.append(p)

        # Role assignment: ANCHOR (top 15%), SKILL (next 35%), TRIGGER (rest), weighted by stability
        ranked = sorted(out, key=lambda x: (x.confidence * STABILITY.get(x.stat_type, 0.7),
                                            abs(x.edge)), reverse=True)
        n = max(1, len(ranked))
        for i, prop in enumerate(ranked):
            pct = (i + 1) / n
            role = "ANCHOR" if pct <= 0.15 else ("SKILL" if pct <= 0.50 else "TRIGGER")
            object.__setattr__(prop, "role", role)
        return ranked

    @staticmethod
    def pair_corr_nfl(a: NFLProp, b: NFLProp) -> float:
        """
        Magnitude-style correlation (0..1). Positive or negative dependence hurts parlay independence.
        Heuristics tuned for NFL.
        """
        score = 0.0

        # 1) Same player (strong)
        if a.player == b.player:
            score += 0.60
            if a.stat_type == b.stat_type:
                score += 0.20

        # 2) Same game baseline
        if a.game_id == b.game_id:
            score += 0.20
            if a.team == b.team:
                score += 0.10

        # 3) Position/prop interactions (same team)
        same_team = a.team == b.team
        if same_team:
            # QB passing ↔ WR/TE receiving metrics
            if a.position == "QB" and b.position in ("WR","TE"):
                if a.stat_type in ("PASS_YDS","PASS_ATTS") and b.stat_type in ("REC","REC_YDS","LONG_REC"):
                    score += 0.25
            if b.position == "QB" and a.position in ("WR","TE"):
                if b.stat_type in ("PASS_YDS","PASS_ATTS") and a.stat_type in ("REC","REC_YDS","LONG_REC"):
                    score += 0.25

            # QB passing ↔ RB rushing (competing volume)
            if ("QB" in (a.position,b.position)) and ("RB" in (a.position,b.position)):
                if {a.stat_type, b.stat_type} & {"PASS_YDS","PASS_ATTS"} and {a.stat_type, b.stat_type} & {"RUSH_YDS","RUSH_ATTS"}:
                    score += 0.22

            # Two WRs/TEs same team (share game script)
            if a.position in ("WR","TE") and b.position in ("WR","TE"):
                score += 0.12

            # TD props cluster together
            if a.stat_type in TD_TYPES and b.stat_type in TD_TYPES:
                score += 0.25

        # 4) Both volatile prop types (longs/TDs)
        if a.stat_type in LONG_TYPES and b.stat_type in LONG_TYPES:
            score += 0.15
        if a.stat_type in TD_TYPES and b.stat_type in LONG_TYPES:
            score += 0.10

        # Cap
        return min(score, 1.0)

    @staticmethod
    def violates_structure(combo: List[NFLProp], cand: NFLProp, cfg: Config) -> bool:
        team_count = defaultdict(int)
        game_count = defaultdict(int)
        player_count = defaultdict(int)
        for p in combo:
            team_count[p.team] += 1
            game_count[p.game_id] += 1
            player_count[p.player] += 1

        if team_count[cand.team] >= cfg.max_same_team:
            return True
        if game_count[cand.game_id] >= cfg.max_same_game:
            return True
        if player_count[cand.player] >= cfg.max_same_player:
            return True

        if cfg.prefer_different_stat and any(p.stat_type == cand.stat_type and p.team == cand.team for p in combo):
            return True

        # Pairwise correlation sum guard
        corr_sum = sum(Logic.pair_corr_nfl(p, cand) for p in combo)
        return corr_sum > cfg.max_pair_corr

# ------------------ Builder ------------------ #
class Builder:
    def __init__(self, cfg: Config):
        self.cfg = cfg

    def _score_combo(self, legs: List[NFLProp]) -> Parlay:
        # Stability-adjusted confidence
        adj_confs = [p.confidence * STABILITY.get(p.stat_type, 0.70) for p in legs]
        total_conf = sum(adj_confs) / len(legs)
        total_edge = sum(abs(p.edge) for p in legs) / len(legs)

        # Correlation penalty (sum of pairwise)
        pairs = list(combinations(legs, 2))
        corr_pen = sum(Logic.pair_corr_nfl(a, b) for a, b in pairs)

        # EV proxy using payout table + per-leg hit prob
        payout = self.cfg.payouts.get(len(legs), 1.0)
        per_leg_p = [max(0.01, min(0.99, (p.confidence/100.0) * STABILITY.get(p.stat_type, 0.70))) for p in legs]
        hit_prob = 1.0
        for pr in per_leg_p:
            hit_prob *= pr
        ev = hit_prob * payout - (1 - hit_prob)

        # Final score: emphasize stability, edge, and EV; penalize correlation
        score = (0.50 * (total_conf/100.0)) + (0.25 * (total_edge/2.0)) + (0.25 * max(-1.0, min(1.0, ev))) - (0.22 * corr_pen)
        return Parlay(legs=legs, score=score, total_conf=total_conf, total_edge=total_edge,
                      corr_penalty=corr_pen, ev=ev, payout=payout,
                      notes={"hit_prob": hit_prob})

    def _rank_pool(self, candidates: List[NFLProp], current: List[NFLProp]) -> List[NFLProp]:
        if self.cfg.sibylla_hook:
            return self.cfg.sibylla_hook(candidates, current)
        # Default: by stability-adjusted confidence, then edge
        ranked = sorted(
            candidates,
            key=lambda p: (p.confidence * STABILITY.get(p.stat_type, 0.70), abs(p.edge)),
            reverse=True
        )
        return ranked

    def _greedy(self, candidates: List[NFLProp], legs: int) -> List[Parlay]:
        anchors = [p for p in candidates if p.role == "ANCHOR"]
        skills  = [p for p in candidates if p.role == "SKILL"]
        triggers= [p for p in candidates if p.role == "TRIGGER"]

        pool_global = anchors + skills + triggers
        results: List[Parlay] = []

        for a in anchors:
            combo = [a]
            pool = [p for p in pool_global if p != a]
            while len(combo) < legs:
                ranked = self._rank_pool(pool, combo)
                picked = None
                # Prefer SKILL → TRIGGER → (another ANCHOR if structurally safe)
                for layer in (skills, triggers, anchors):
                    for p in ranked:
                        if p not in layer: 
                            continue
                        if Logic.violates_structure(combo, p, self.cfg):
                            continue
                        picked = p
                        break
                    if picked:
                        break
                if not picked:
                    break
                combo.append(picked)
                if picked in pool: pool.remove(picked)

            if len(combo) == legs:
                results.append(self._score_combo(combo))

        # Dedup & sort
        seen, uniq = set(), []
        for r in sorted(results, key=lambda x: (-x.score, -x.total_conf, x.corr_penalty)):
            key = tuple(sorted((p.prop_id, p.decision) for p in r.legs))
            if key in seen: 
                continue
            seen.add(key); uniq.append(r)
        return uniq

    def build(self, props: List[NFLProp]) -> Dict[int, List[Parlay]]:
        validated = Logic.validate_props(props, self.cfg)
        out: Dict[int, List[Parlay]] = {}
        for L in self.cfg.legs_options:
            out[L] = self._greedy(validated, legs=L)
        return out

# ------------------ Example Sibylla Hook (NFL) ------------------ #
def sibylla_nfl(candidates: List[NFLProp], current: List[NFLProp]) -> List[NFLProp]:
    """
    Prefer: dome/no wind, non-questionable injury tags, positive edge, stable stats,
    avoid stacking from same team when combo already has that team.
    """
    used_teams = {p.team for p in current}
    scored = []
    for p in candidates:
        boost = 0
        # weather/context
        if p.is_dome or p.wind_mph <= 8: boost += 2
        if p.injury_tag in ("Q","OUT"): boost -= 3
        if p.vegas_total >= 47.5: boost += 1
        if p.vegas_spread <= -6.0 and p.stat_type in ("RUSH_ATTS","RUSH_YDS"): boost += 1  # run script when favored
        # stability + confidence
        if STABILITY.get(p.stat_type, 0.7) >= 0.85: boost += 1
        if p.confidence >= 90: boost += 2
        # diversify teams
        if p.team in used_teams: boost -= 1
        # Store as (sort_key_1, sort_key_2, sort_key_3, prop) - all numeric except last
        scored.append((-(boost), -(p.confidence * STABILITY.get(p.stat_type, 0.7)), -abs(p.edge), p.prop_id, p))
    scored.sort(key=lambda x: (x[0], x[1], x[2], x[3]))  # Sort by first 4 elements only
    return [x[-1] for x in scored]
