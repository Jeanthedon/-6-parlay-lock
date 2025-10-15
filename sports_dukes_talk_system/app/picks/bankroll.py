import os
from typing import Dict

def get_bankroll_config() -> Dict:
    start = float(os.getenv("STARTING_BANKROLL", "1500"))
    unit_pct = float(os.getenv("UNIT_SIZE_PERCENT", "1.5"))
    unit = round(start * (unit_pct/100.0), 2)
    return {"bankroll": start, "unit_pct": unit_pct, "unit": unit}

def kelly_sizing(edge_percent: float, base_unit: float) -> float:
    # Very light Kelly proxy: scale with edge strength (capped 0.5x .. 2.0x unit)
    scale = max(0.5, min(2.0, edge_percent/10.0))
    return round(base_unit * scale, 2)
