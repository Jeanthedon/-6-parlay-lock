import re
from typing import Optional

INTENT_PATTERNS = [
    ("what_hit", r"(what'?s|whats|what is).*(hittin|hitting|live|good).*(today)?"),
    ("build_parlay", r"(build|make|cook).*(parlay|3-?leg|two|three)"),
    ("bankroll", r"(bankroll|unit|kelly)"),
    ("log_win", r"(log win|won)\s*(?P<amount>\d+(?:\.\d+)?)"),
    ("log_loss", r"(log loss|lost)\s*(?P<amount>\d+(?:\.\d+)?)"),
    ("help", r"\bhelp\b"),
    ("quit", r"\b(quit|exit)\b"),
]

def parse_intent(text: str) -> (str, dict):
    t = text.lower().strip()
    for name, pattern in INTENT_PATTERNS:
        m = re.search(pattern, t)
        if m:
            return name, m.groupdict()
    # league extraction
    league = None
    for key in ["nfl","mlb","nba","cfb","nhl"]:
        if key in t:
            league = key
            break
    return "chat", {"league": league}
