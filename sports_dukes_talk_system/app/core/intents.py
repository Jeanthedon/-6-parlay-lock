from typing import Optional

def normalize_league(raw: Optional[str]) -> str:
    if not raw:
        return "nfl"
    m = raw.lower()
    if m in {"nfl","mlb","nba","cfb","nhl"}:
        return m
    return "nfl"
