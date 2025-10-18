from typing import NamedTuple, Tuple, Any

class Leg(NamedTuple):
    player: str
    team: str
    game_id: str
    prop_type: str
    side: str
    line: float
    venice_conf: float
    model_projection: float
    edge: float
    book_diff: float
    override: str
    variance: str
    trust_tier: str
    flags: Tuple[Any, ...]
    stadium: str
    opponent: str
