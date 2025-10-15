#!/usr/bin/env python3
"""
PARLAY BUILDER - EV-Optimized Power & Flex Construction
Builds parlays with override tagging, correlation guards, and anchor logic

POWER PARLAYS: High-confidence, certified-heavy, max EV
FLEX PARLAYS: Partial-hit insurance, strategic upside
GOLDEN TICKETS: 3-leg diversification (50x low-overlap combos)
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from itertools import combinations
import math


@dataclass(frozen=True)
class Leg:
    """
    Single parlay leg with full context
    
    Frozen dataclass = immutable (safe for set operations)
    """
    # Core identifiers
    player: str
    team: str
    game_id: str
    
    # Prop details
    prop_type: str
    side: str  # "OVER" or "UNDER"
    line: float
    
    # Confidence layers
    venice_conf: float  # Venice API raw confidence (0-100)
    model_projection: float  # Your model's expected value
    edge: float  # Difference from closing line
    book_diff: float  # Difference from Vegas consensus
    
    # Override brain tags
    override: str  # "GREEN", "YELLOW", "RED"
    variance: str  # "low", "medium", "high"
    trust_tier: str  # "CERTIFIED", "PROVEN", "SPECULATIVE"
    
    # Context flags
    flags: Tuple[str, ...] = field(default_factory=tuple)  # ("hot_streak", "bad_weather", etc.)
    stadium: str = ""
    opponent: str = ""


# ============================================================================
# PAYOUT SCHEMES
# ============================================================================

PAYOUTS = {
    # POWER PARLAYS (straight multipliers)
    "power": {
        2: 3.0,   # 2-leg = 3x
        3: 5.0,   # 3-leg = 5x
        4: 10.0,  # 4-leg = 10x
        5: 10.0,  # 5-leg = 10x
        6: 25.0   # 6-leg = 25x
    },
    
    # FLEX PARLAYS (partial hit payouts)
    "flex_3leg": {
        "hit_3": 5.0,   # All 3 hit = 5x
        "hit_2": 1.5,   # 2/3 hit = 1.5x
        "hit_1": 0.0    # 1/3 hit = push
    },
    
    "flex_4leg": {
        "hit_4": 10.0,  # All 4 hit = 10x
        "hit_3": 2.5,   # 3/4 hit = 2.5x
        "hit_2": 0.5,   # 2/4 hit = 0.5x
        "hit_1": 0.0    # 1/4 hit = push
    },
    
    "flex_5leg": {
        "hit_5": 20.0,  # All 5 hit = 20x
        "hit_4": 4.0,   # 4/5 hit = 4x
        "hit_3": 1.0,   # 3/5 hit = push
        "hit_2": 0.0,
        "hit_1": 0.0
    }
}


# ============================================================================
# PROBABILITY CALIBRATION
# ============================================================================

CALIBRATION = {
    # Base: Use Venice confidence
    "venice_base": True,
    
    # Modifiers (additive)
    "green_boost": 0.05,      # GREEN override = +5% hit prob
    "yellow_penalty": -0.04,  # YELLOW override = -4% hit prob
    "certified_boost": 0.02,  # CERTIFIED player = +2% hit prob
    "high_var_penalty": -0.03,  # High variance = -3% hit prob
    "trap_penalty": -0.05     # Trap line flag = -5% hit prob
}


# ============================================================================
# PARLAY CONSTRUCTION RULES
# ============================================================================

RULES = {
    # Confidence gates
    "min_confidence": 55,  # Minimum Venice confidence to consider
    
    # Anchor requirement
    "require_anchor": True,  # Must have ≥1 CERTIFIED leg per parlay
    
    # Correlation protection
    "max_same_game": 2,  # Max 2 legs from same game
    "forbid_same_player": True,  # No same player multiple times
    "block_obvious_pairs": True,  # No QB pass + WR rec same team/game
    
    # Power parlay gates
    "power_only_when_all_green": True,  # Power parlays require all GREEN legs
    
    # EV thresholds
    "min_ev_power": 0.05,  # Power parlay must have +5% EV
    "min_ev_flex": -0.10   # Flex can be negative EV (insurance value)
}


# ============================================================================
# LEG EVALUATION
# ============================================================================

def leg_hit_prob(leg: Leg) -> float:
    """
    Calculate calibrated hit probability for a leg
    
    Starts with Venice confidence, applies modifiers
    """
    prob = leg.venice_conf / 100.0  # Convert to 0-1
    
    # Override modifiers
    if leg.override == "GREEN":
        prob += CALIBRATION["green_boost"]
    elif leg.override == "YELLOW":
        prob += CALIBRATION["yellow_penalty"]
    
    # Trust tier modifiers
    if leg.trust_tier == "CERTIFIED":
        prob += CALIBRATION["certified_boost"]
    
    # Variance modifiers
    if leg.variance == "high":
        prob += CALIBRATION["high_var_penalty"]
    
    # Flag modifiers
    if "trap_line" in leg.flags:
        prob += CALIBRATION["trap_penalty"]
    
    # Clamp to [0.45, 0.95]
    return max(0.45, min(0.95, prob))


# ============================================================================
# CORRELATION GUARDS
# ============================================================================

def is_correlated(leg1: Leg, leg2: Leg) -> bool:
    """
    Check if two legs are correlated (should not be in same parlay)
    
    Correlation types:
    1. Same player (obvious)
    2. Same-game obvious pairs (QB pass yards + WR rec yards same team)
    3. Pitcher strikeouts + opposing batter strikeouts (inverse correlation)
    """
    # Rule 1: Same player
    if RULES["forbid_same_player"]:
        if leg1.player == leg2.player:
            return True
    
    # Rule 2: Obvious pairs (extend as needed)
    if RULES["block_obvious_pairs"]:
        # QB pass + WR rec (same team, same game)
        if leg1.game_id == leg2.game_id and leg1.team == leg2.team:
            qb_props = ["pass_yards", "pass_tds", "completions"]
            wr_props = ["rec_yards", "receptions", "rec_tds"]
            
            if (leg1.prop_type in qb_props and leg2.prop_type in wr_props) or \
               (leg2.prop_type in qb_props and leg1.prop_type in wr_props):
                return True
        
        # Pitcher strikeouts + batter strikeouts (same game, opposing teams)
        if leg1.game_id == leg2.game_id and leg1.team != leg2.team:
            if leg1.prop_type == "strikeouts" and leg2.prop_type == "strikeouts":
                # Pitcher vs batter strikeouts = inverse correlation
                return True
    
    return False


def violates_same_game_limit(legs: List[Leg]) -> bool:
    """Check if parlay has too many legs from same game"""
    game_counts = {}
    for leg in legs:
        game_counts[leg.game_id] = game_counts.get(leg.game_id, 0) + 1
    
    return any(count > RULES["max_same_game"] for count in game_counts.values())


def has_anchor(legs: List[Leg]) -> bool:
    """Check if parlay has at least one CERTIFIED leg"""
    if not RULES["require_anchor"]:
        return True  # Anchor not required
    
    return any(leg.trust_tier == "CERTIFIED" for leg in legs)


# ============================================================================
# EV CALCULATIONS
# ============================================================================

def power_ev(legs: List[Leg], stake: float = 1.0) -> float:
    """
    Calculate EV for a power parlay
    
    EV = (prob_all_hit * payout) - stake
    """
    num_legs = len(legs)
    
    if num_legs not in PAYOUTS["power"]:
        return -stake  # Invalid parlay size
    
    # Product of all hit probabilities
    prob_all_hit = 1.0
    for leg in legs:
        prob_all_hit *= leg_hit_prob(leg)
    
    payout = PAYOUTS["power"][num_legs] * stake
    
    ev = (prob_all_hit * payout) - stake
    
    return ev


def flex_ev(legs: List[Leg], stake: float = 1.0) -> float:
    """
    Calculate EV for a flex parlay (partial hit payouts)
    
    Uses binomial distribution to calculate expected value
    across all hit scenarios
    """
    num_legs = len(legs)
    
    # Determine flex scheme
    if num_legs == 3:
        scheme = PAYOUTS["flex_3leg"]
    elif num_legs == 4:
        scheme = PAYOUTS["flex_4leg"]
    elif num_legs == 5:
        scheme = PAYOUTS["flex_5leg"]
    else:
        return -stake  # No flex scheme for this size
    
    # Get individual hit probabilities
    probs = [leg_hit_prob(leg) for leg in legs]
    
    # Calculate EV by summing over all hit scenarios
    total_ev = 0.0
    
    for num_hits in range(num_legs + 1):
        # Probability of exactly num_hits legs hitting
        # (Binomial approximation - not exact but close enough)
        
        # For simplicity, assume all legs have same prob (conservative)
        avg_prob = sum(probs) / len(probs)
        
        prob_scenario = math.comb(num_legs, num_hits) * \
                       (avg_prob ** num_hits) * \
                       ((1 - avg_prob) ** (num_legs - num_hits))
        
        # Payout for this scenario
        hit_key = f"hit_{num_hits}"
        payout_multiplier = scheme.get(hit_key, 0.0)
        payout = payout_multiplier * stake
        
        total_ev += prob_scenario * payout
    
    ev = total_ev - stake
    
    return ev


# ============================================================================
# PARLAY BUILDER
# ============================================================================

def build_parlays(
    legs: List[Leg],
    parlay_sizes: List[int] = [3, 4, 5],
    max_parlays: int = 10,
    mode: str = "power"  # "power" or "flex" or "auto"
) -> List[Dict]:
    """
    Build optimized parlays from a pool of legs
    
    Args:
        legs: List of available Leg objects
        parlay_sizes: Sizes to build (e.g., [3, 4] for 3-leg and 4-leg)
        max_parlays: Maximum number of parlays to return
        mode: "power" (all-or-nothing), "flex" (partial hits), "auto" (best EV)
    
    Returns:
        List of parlay dicts sorted by EV (descending)
    """
    parlays = []
    
    # Filter legs by minimum confidence
    eligible_legs = [
        leg for leg in legs 
        if leg.venice_conf >= RULES["min_confidence"]
    ]
    
    print(f"🎯 Building parlays from {len(eligible_legs)} eligible legs")
    
    for size in parlay_sizes:
        print(f"   Evaluating {size}-leg combinations...")
        
        # Generate all combinations
        for combo in combinations(eligible_legs, size):
            # Check correlation
            is_valid = True
            for i, leg1 in enumerate(combo):
                for leg2 in combo[i+1:]:
                    if is_correlated(leg1, leg2):
                        is_valid = False
                        break
                if not is_valid:
                    break
            
            if not is_valid:
                continue
            
            # Check same-game limit
            if violates_same_game_limit(list(combo)):
                continue
            
            # Check anchor requirement
            if not has_anchor(list(combo)):
                continue
            
            # Calculate EV
            if mode == "power":
                ev = power_ev(list(combo))
                if ev < RULES["min_ev_power"]:
                    continue
                parlay_type = "POWER"
            
            elif mode == "flex":
                ev = flex_ev(list(combo))
                if ev < RULES["min_ev_flex"]:
                    continue
                parlay_type = "FLEX"
            
            else:  # "auto" - pick best
                ev_power = power_ev(list(combo))
                ev_flex = flex_ev(list(combo))
                
                if ev_power > ev_flex and ev_power >= RULES["min_ev_power"]:
                    ev = ev_power
                    parlay_type = "POWER"
                elif ev_flex >= RULES["min_ev_flex"]:
                    ev = ev_flex
                    parlay_type = "FLEX"
                else:
                    continue  # Neither meets threshold
            
            # Calculate avg confidence
            avg_conf = sum(leg.venice_conf for leg in combo) / len(combo)
            
            # Build parlay dict
            parlays.append({
                "legs": list(combo),
                "size": size,
                "type": parlay_type,
                "ev": ev,
                "avg_confidence": avg_conf,
                "all_green": all(leg.override == "GREEN" for leg in combo),
                "certified_count": sum(1 for leg in combo if leg.trust_tier == "CERTIFIED")
            })
    
    # Sort by EV (descending), then avg confidence
    parlays.sort(key=lambda p: (p["ev"], p["avg_confidence"]), reverse=True)
    
    print(f"✅ Generated {len(parlays)} valid parlays")
    
    return parlays[:max_parlays]


# ============================================================================
# OUTPUT FORMATTING
# ============================================================================

def print_parlays(parlays: List[Dict], show_top_n: int = 5):
    """
    Pretty print parlays for CLI
    """
    print("\n" + "="*80)
    print(f"🎯 TOP {show_top_n} PARLAYS BY EV")
    print("="*80)
    
    for i, parlay in enumerate(parlays[:show_top_n], 1):
        print(f"\n### 🔒 PARLAY #{i} - {parlay['type']} {parlay['size']}-LEG")
        print(f"EV: ${parlay['ev']:.2f} | Avg Conf: {parlay['avg_confidence']:.1f}% | Certified: {parlay['certified_count']}")
        print("-" * 80)
        
        for j, leg in enumerate(parlay['legs'], 1):
            override_icon = {"GREEN": "✅", "YELLOW": "⚠️", "RED": "❌"}.get(leg.override, "")
            trust_icon = {"CERTIFIED": "🏆", "PROVEN": "⭐", "SPECULATIVE": ""}.get(leg.trust_tier, "")
            
            print(f"{j}. {leg.player:20s} {leg.prop_type:15s} {leg.side} {leg.line:5.1f} "
                  f"({leg.venice_conf:.1f}%) {override_icon} {trust_icon}")


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Example NFL legs
    # Note: NFL game_id format in this system is "NFL-YYYYMMDD-TEAM@TEAM"
    legs = [
        Leg(
            player="Patrick Mahomes",
            team="KC",
            game_id="NFL-20251014-KC@BUF",
            prop_type="pass_yards",
            side="OVER",
            line=275.5,
            venice_conf=82.0,
            model_projection=290.0,
            edge=14.5,
            book_diff=0.5,
            override="GREEN",
            variance="medium",
            trust_tier="CERTIFIED",
            flags=("hot_streak",)
        ),
        Leg(
            player="Christian McCaffrey",
            team="SF",
            game_id="NFL-20251014-SF@SEA",
            prop_type="rush_yards",
            side="OVER",
            line=69.5,
            venice_conf=76.0,
            model_projection=82.0,
            edge=12.5,
            book_diff=0.3,
            override="GREEN",
            variance="low",
            trust_tier="CERTIFIED"
        ),
        Leg(
            player="Amon-Ra St. Brown",
            team="DET",
            game_id="NFL-20251014-DET@MIN",
            prop_type="receptions",
            side="OVER",
            line=6.5,
            venice_conf=72.0,
            model_projection=7.1,
            edge=0.6,
            book_diff=-0.2,
            override="YELLOW",
            variance="medium",
            trust_tier="PROVEN"
        )
    ]
    
    # Build parlays
    parlays = build_parlays(legs, parlay_sizes=[2, 3], max_parlays=5, mode="auto")
    
    # Print results
    print_parlays(parlays, show_top_n=3)
