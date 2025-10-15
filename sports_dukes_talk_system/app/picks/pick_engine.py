import json, os
from typing import List, Dict
from statistics import mean

from .venice_provider import VeniceProvider
from .prizepicks_provider import PrizePicksProvider
from .sportsbook_validator import validate_lines

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sample_props.json")

def load_sample(league: str) -> List[Dict]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [p for p in data["props"] if data["league"] == league]

def enrich_with_edge(props: List[Dict]) -> List[Dict]:
    # Edge = ((proj - line) / line) * 100 (clip range)
    enriched = []
    for p in props:
        line = float(p["line"])
        proj = float(p["model_proj"])
        edge = ((proj - line) / max(1.0, line)) * 100.0
        p2 = dict(p)
        p2["edge"] = float(max(-50.0, min(50.0, edge)))
        enriched.append(p2)
    return enriched

def fetch_and_score(league: str) -> List[Dict]:
    # Attempt real providers first
    all_props: List[Dict] = []
    for provider in (VeniceProvider(), PrizePicksProvider()):
        try:
            all_props.extend(provider.fetch_props(league))
        except Exception:
            pass

    if not all_props:
        all_props = load_sample(league)

    all_props = validate_lines(all_props)
    all_props = enrich_with_edge(all_props)
    # Sort by descending edge, then lower variance first
    variance_rank = {"low":0, "medium":1, "high":2}
    all_props.sort(key=lambda p: (-p["edge"], variance_rank.get(p.get("variance","medium"), 1)))
    return all_props
