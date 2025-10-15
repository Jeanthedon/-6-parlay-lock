# prop_intelligence_engine.py
# -----------------------------------------------------------------------------
# A robust, production-ready Prop Intelligence Engine.
# - Works on dict-like "prop" inputs (scraped or API-fed)
# - Adds matchup tags, volatility, trend smoothing, narrative context, presentation reads
# - Produces: confidence score, final tier, suggested lean (over/under) and reason set
# -----------------------------------------------------------------------------

from typing import Dict, Any, List

# ----------------------------- Config Weights --------------------------------
WEIGHTS = {
    "matchup_weak": 0.18,
    "matchup_pressure_bad_for_over": -0.10,
    "vol_low": 0.12,
    "vol_med": 0.04,
    "vol_high": -0.10,
    "trend_hot": 0.10,
    "trend_cold": -0.10,
    "presentation_green": 0.08,
    "presentation_trap": -0.15,
    "storyline_redemption": 0.10,
    "storyline_usage_spike": 0.10,
    "storyline_injury_risk": -0.22,
    "projection_delta_over": 0.20,    # reward when model > line
    "projection_delta_under": 0.20,   # reward when model < line
    "line_movement_with_us": 0.08,
    "line_movement_against_us": -0.10,
}

# Thresholds for tiers (adjusted for real-world data)
TIERS = [
    (0.35, "💎 ELITE"),    # Lowered from 0.42
    (0.22, "💰 STRONG"),   # Lowered from 0.28
    (0.12, "✅ EDGE"),     # Lowered from 0.16
    (-999, "⚠️ PASS"),
]

def _add_reason(reasons: List[str], text: str):
    if text not in reasons:
        reasons.append(text)

def _matchup_tags(prop: Dict[str, Any], reasons: List[str]) -> float:
    s = 0.0
    stat_type = str(prop.get("stat_type", "")).lower()
    opp = prop.get("opponent_stats", {}) or {}

    weak = False
    if "pass" in stat_type and opp.get("pass_def_rank", 16) >= 28:
        _add_reason(reasons, "🚨 Weak Pass Defense")
        weak = True
    if "rush" in stat_type and opp.get("rush_def_rank", 16) >= 28:
        _add_reason(reasons, "🚨 Weak Run Defense")
        weak = True
    if any(k in stat_type for k in ["rebound", "rebounds"]) and opp.get("rebound_rank", 16) >= 28:
        _add_reason(reasons, "🚨 Weak Rebounding Team")
        weak = True

    if weak:
        s += WEIGHTS["matchup_weak"]

    # Pressure: hurts overs on passing yards/TDs, helps unders
    if "pass" in stat_type and opp.get("qb_pressure_rank", 32) <= 5:
        _add_reason(reasons, "🛡️ High-Pressure Defense (Top-5)")
        s += WEIGHTS["matchup_pressure_bad_for_over"]

    return s

def _volatility(prop: Dict[str, Any], reasons: List[str]) -> float:
    std = float(prop.get("std_dev", 0.55))
    if std <= 0.30:
        _add_reason(reasons, "🧊 Low Volatility")
        return WEIGHTS["vol_low"]
    elif std <= 0.60:
        _add_reason(reasons, "🌫 Medium Volatility")
        return WEIGHTS["vol_med"]
    else:
        _add_reason(reasons, "🔥 High Volatility")
        return WEIGHTS["vol_high"]

def _trend(prop: Dict[str, Any], reasons: List[str]) -> float:
    # Beta(2,2) prior smoothing on hit_rate with sample_size (last N games)
    hit_rate = float(prop.get("recent_hit_rate", 0.5))
    n = int(prop.get("games_tracked", 5))
    alpha0, beta0 = 2.0, 2.0
    alpha = alpha0 + hit_rate * max(n, 0)
    beta = beta0 + (1 - hit_rate) * max(n, 0)
    smoothed = alpha / (alpha + beta)

    if smoothed >= 0.70:
        _add_reason(reasons, f"📈 Hot Streak ({smoothed:.0%})")
        return WEIGHTS["trend_hot"]
    elif smoothed <= 0.40:
        _add_reason(reasons, f"📉 Cold Streak ({smoothed:.0%})")
        return WEIGHTS["trend_cold"]
    else:
        _add_reason(reasons, f"↔️ Mixed Form ({smoothed:.0%})")
        return 0.0

def _presentation(prop: Dict[str, Any], reasons: List[str]) -> float:
    points = 0.0
    line = str(prop.get("line", ""))
    featured = bool(prop.get("featured", False))
    placement = str(prop.get("placement", "middle"))

    if "0.5" in line or featured:
        _add_reason(reasons, "💚 Green Goblin (High-Visibility / 0.5 Line)")
        points += WEIGHTS["presentation_green"]

    if placement.lower() == "low" or bool(prop.get("public_bait", False)):
        _add_reason(reasons, "💀 Trap Display (Public Bait / Low Placement)")
        points += WEIGHTS["presentation_trap"]

    return points

def _storyline(prop: Dict[str, Any], reasons: List[str]) -> float:
    txt = str(prop.get("news", "")).lower()
    score = 0.0
    if any(k in txt for k in ["revenge game", "bounce back", "statement game"]):
        _add_reason(reasons, "🔮 Narrative: Redemption/Statement")
        score += WEIGHTS["storyline_redemption"]
    if any(k in txt for k in ["role change", "featured back", "new starter", "snaps increasing", "minutes increase"]):
        _add_reason(reasons, "🧠 Usage Spike / Role Shift")
        score += WEIGHTS["storyline_usage_spike"]
    if any(k in txt for k in ["injury", "questionable", "limited", "pitch count", "snap count", "minutes restriction"]):
        _add_reason(reasons, "🚑 Injury / Restriction Risk")
        score += WEIGHTS["storyline_injury_risk"]
    return score

def _projection_delta(prop: Dict[str, Any], reasons: List[str]) -> float:
    # model_projection - line
    delta = None
    if prop.get("model_projection") is not None and prop.get("line") is not None:
        try:
            delta = float(prop["model_projection"]) - float(prop["line"])
        except Exception:
            delta = None

    if delta is None:
        return 0.0

    # Encourage direction in favor of delta with logistic dampening
    if delta > 0:
        _add_reason(reasons, f"📐 Model > Line by +{delta:.2f} → Over lean")
        return WEIGHTS["projection_delta_over"] * min(abs(delta) / 2.0, 1.0)
    elif delta < 0:
        _add_reason(reasons, f"📐 Model < Line by {delta:.2f} → Under lean")
        return WEIGHTS["projection_delta_under"] * min(abs(delta) / 2.0, 1.0)
    return 0.0

def _line_movement(prop: Dict[str, Any], reasons: List[str]) -> float:
    # Optional field: movement = current_line - open_line (positive means line moved up)
    move = prop.get("line_movement")
    if move is None:
        return 0.0
    try:
        mv = float(move)
    except Exception:
        return 0.0

    # If model leans over and line moved up → with us. If model leans under and line moved down → with us.
    delta = None
    if prop.get("model_projection") is not None and prop.get("line") is not None:
        try:
            delta = float(prop["model_projection"]) - float(prop["line"])
        except Exception:
            delta = None

    if delta is None:
        return 0.0

    if (delta > 0 and mv > 0) or (delta < 0 and mv < 0):
        _add_reason(reasons, f"🧭 Market drift with our lean ({mv:+.2f})")
        return WEIGHTS["line_movement_with_us"]
    else:
        _add_reason(reasons, f"🧭 Market drift against our lean ({mv:+.2f})")
        return WEIGHTS["line_movement_against_us"]

def _tier(score: float) -> str:
    for thr, name in TIERS:
        if score >= thr:
            return name
    return "⚠️ PASS"

def _lean(prop: Dict[str, Any], reasons: List[str]) -> str:
    # Decide over/under leaning using projection + modifiers
    delta = None
    try:
        if prop.get("model_projection") is not None and prop.get("line") is not None:
            delta = float(prop["model_projection"]) - float(prop["line"])
    except Exception:
        delta = None

    # Narrative / pressure can nudge lean
    nudge = 0.0
    if any("High-Pressure Defense" in r for r in reasons) and "pass" in str(prop.get("stat_type","")).lower():
        nudge -= 0.05  # pressure favors unders on pass props

    if delta is None:
        return "NEUTRAL"

    if delta + nudge > 0.05:
        return "OVER"
    elif delta + nudge < -0.05:
        return "UNDER"
    else:
        return "NEUTRAL"

def analyze_prop(prop: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze a single prop dict and return an enriched profile.

    Expected optional fields in `prop`:
      - player, team, opponent
      - stat_type (e.g., "Passing TDs", "Rushing Yards", "Rebounds")
      - line (float)
      - model_projection (float)  # your Venice/Sportradar/ensemble output
      - std_dev (float)           # variance estimate for this stat
      - recent_hit_rate (0..1)    # last N games hit percentage for this prop type
      - games_tracked (int)       # N for smoothing
      - opponent_stats: {pass_def_rank, rush_def_rank, rebound_rank, qb_pressure_rank, run_stop_win_rate, ...}
      - featured (bool), placement ("high"/"middle"/"low"), public_bait (bool)
      - news (str)                # headlines/notes for narrative analysis
      - line_movement (float)     # current_line - open_line

    Returns a dict with fields:
      score, tier, lean, reasons[], tags{matchup, volatility, trend, presentation, storyline}
    """
    reasons: List[str] = []
    score = 0.0

    # Component scores
    score += _matchup_tags(prop, reasons)
    score += _volatility(prop, reasons)
    score += _trend(prop, reasons)
    score += _presentation(prop, reasons)
    score += _storyline(prop, reasons)
    score += _projection_delta(prop, reasons)
    score += _line_movement(prop, reasons)

    # Clamp score to sane bounds [-1, 1]
    score = max(min(score, 1.0), -1.0)

    # Tiering & Lean
    tier = _tier(score)
    lean = _lean(prop, reasons)

    # Tag summary (human-readable)
    tags = {
        "matchup": [r for r in reasons if r.startswith("🚨") or r.startswith("🛡️")],
        "volatility": [r for r in reasons if r.startswith("🧊") or r.startswith("🌫") or r.startswith("🔥")],
        "trend": [r for r in reasons if r.startswith("📈") or r.startswith("📉") or r.startswith("↔️")],
        "presentation": [r for r in reasons if r.startswith("💚") or r.startswith("💀")],
        "storyline": [r for r in reasons if r.startswith("🔮") or r.startswith("🧠") or r.startswith("🚑")],
        "market": [r for r in reasons if r.startswith("🧭") or r.startswith("📐")],
    }

    return {
        "player": prop.get("player"),
        "team": prop.get("team"),
        "opponent": prop.get("opponent"),
        "stat_type": prop.get("stat_type"),
        "line": prop.get("line"),
        "model_projection": prop.get("model_projection"),
        "score": round(score, 3),
        "tier": tier,
        "lean": lean,
        "reasons": reasons,
        "tags": tags,
    }
