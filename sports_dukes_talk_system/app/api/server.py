from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from ..core.nlp import parse_intent
from ..core.intents import normalize_league
from ..core.style import tone_wrap, format_parlay_response
from ..picks.pick_engine import fetch_and_score
from ..picks.parlay_builder import build_precision_parlay
from ..picks.bankroll import get_bankroll_config, kelly_sizing

app = FastAPI(title="Sports Dukes — Talk-To-Your-System")

class AskRequest(BaseModel):
    message: str
    league: Optional[str] = None
    legs: Optional[int] = 3

class AskResponse(BaseModel):
    reply: str

@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    intent, slots = parse_intent(req.message)
    league = normalize_league(req.league or slots.get("league"))
    if intent in {"what_hit","build_parlay","chat"}:
        props = fetch_and_score(league)
        legs = req.legs or 3
        parlay, notes = build_precision_parlay(props, max_legs=legs)
        br = get_bankroll_config()
        stake = kelly_sizing(parlay["total_edge"], br["unit"])
        notes.append(f"Suggested stake ~ ${stake} (unit ${br['unit']} @ {br['unit_pct']}% of bankroll).")
        reply = format_parlay_response(parlay, notes)
        return AskResponse(reply=reply)
    elif intent == "bankroll":
        br = get_bankroll_config()
        return AskResponse(reply=tone_wrap(f"""Bankroll: ${br['bankroll']:.2f}
Unit size: ${br['unit']:.2f} ({br['unit_pct']}%)
When edge spikes, we scale 0.5×–2.0× units (Kelly‑lite)."""))
    else:
        return AskResponse(reply=tone_wrap("Locked in. Ask me what’s hittin’ (e.g., 'what’s hittin today nfl')."))
