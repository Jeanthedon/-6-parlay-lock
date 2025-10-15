from typing import List, Dict, Tuple
from .trap_filters import apply_trap_filters

def suggest_play_type(legs: List[Dict]) -> str:
    # If any high variance leg exists, prefer FLEX; else POWER
    return "flex" if any(l.get("variance") == "high" for l in legs) else "power"

def build_precision_parlay(props: List[Dict], max_legs: int = 3) -> Tuple[Dict, List[str]]:
    # Apply traps
    filtered, notes = apply_trap_filters(props)
    legs = filtered[:max_legs]
    total_edge = sum(l["edge"] for l in legs)
    play_type = suggest_play_type(legs)
    return {"legs": legs, "play_type": play_type, "total_edge": total_edge}, notes
