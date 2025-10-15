import os
from dotenv import load_dotenv
from app.core.nlp import parse_intent
from app.core.intents import normalize_league
from app.core.style import tone_wrap, format_parlay_response
from app.picks.pick_engine import fetch_and_score
from app.picks.parlay_builder import build_precision_parlay
from app.picks.bankroll import get_bankroll_config, kelly_sizing
from app.core.memory import log_result

def help_text():
    return tone_wrap("""
Commands:
  what's hittin today nfl       -> returns a precision 2–3 leg
  build a 3-leg for nfl         -> forces 3 legs
  bankroll                      -> show bankroll + unit
  log win 250 / log loss 50     -> record result
  help                          -> show this
  quit                          -> exit
""")

def main():
    load_dotenv()
    print(tone_wrap("Yo. I’m locked in. What do you want to cook? (type 'help' for options)"))
    while True:
        try:
            q = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nStay disciplined. Exiting.")
            break

        if not q:
            continue

        intent, slots = parse_intent(q)
        if intent == "quit":
            print("Stay disciplined. Exiting.")
            break
        if intent == "help":
            print(help_text()); continue
        if intent == "bankroll":
            br = get_bankroll_config()
            print(tone_wrap(f"""Bankroll: ${br['bankroll']:.2f}
Unit size: ${br['unit']:.2f} ({br['unit_pct']}%)
Kelly‑lite scaling: 0.5×–2.0× based on total edge.""")); continue
        if intent == "log_win":
            amt = float(slots.get("amount", 0))
            log_result("win", amt)
            print(tone_wrap(f"Logged win: ${amt:.2f}. Nice work.")); continue
        if intent == "log_loss":
            amt = float(slots.get("amount", 0))
            log_result("loss", amt)
            print(tone_wrap(f"Logged loss: ${amt:.2f}. We learn and adjust.")); continue

        league = normalize_league(slots.get("league"))
        legs = 3 if "3-leg" in q or "3 leg" in q else 3
        props = fetch_and_score(league)
        parlay, notes = build_precision_parlay(props, max_legs=legs)
        br = get_bankroll_config()
        stake = kelly_sizing(parlay["total_edge"], br["unit"])
        notes.append(f"Suggested stake ~ ${stake} (unit ${br['unit']} @ {br['unit_pct']}% of bankroll).")
        print(format_parlay_response(parlay, notes))

if __name__ == "__main__":
    main()
