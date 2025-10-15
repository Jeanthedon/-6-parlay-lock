# Sports Dukes — Talk-To-Your-System (MVP)

A lightweight, **conversational** betting assistant that talks in your voice, parses your intent
("yo what’s hittin’ today?"), pulls props (real providers if keys are set; else sample data),
applies trap filters + bankroll logic, and returns a clean **3‑leg or 2‑leg** suggestion with your tone.

## Quickstart

```bash
# 1) Create and activate venv (recommended)
python3 -m venv .venv && source .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) Copy env and add your real keys (optional for live-mode)
cp .env.example .env
# edit .env and set: VENICE_API_KEY=..., SPORTSDATAIO_API_KEY=..., SPORTRADAR_API_KEY=...

# 4a) Run CLI (chat in terminal)
python app/main.py

# 4b) Run API server (optional)
uvicorn app.api.server:app --host 0.0.0.0 --port 8000 --reload
```

## What’s Included

- **Conversational Engine**: understands short, natural requests (ask/what’s hittin, build me a parlay, bankroll check).
- **Voice/Style Layer**: responses come back in **your tone** (calm, clear, locked‑in).
- **Pick Engine**: stubs to plug real providers (Venice, PrizePicks, SportsDataIO). Uses live if keys exist, otherwise sample slate.
- **Trap Filters**: basic filters (injury/variance placeholders + line movement sanity checks).
- **Parlay Builder**: 2–3 leg **precision** by default. Suggests **flex vs power** based on edge/variance.
- **Bankroll Manager**: simple Kelly-lite for sizing guidance.
- **Memory**: JSON memory of recent chats, wins/losses, preferred play style.

> This is an MVP designed to be **plug‑and‑play** and then expanded. All provider stubs have
> clear TODOs to wire your real fetchers (Venice, PrizePicks/Underdog, Sportradar, SportsDataIO).

## Commands (CLI)

- `what's hittin today (nfl|mlb|nba|cfb)` – pulls props, scores edges, returns 2–3 leg stack.
- `build a 3-leg for (nfl|mlb|cfb)` – forces a 3‑leg build.
- `bankroll` – shows current bankroll & suggested unit.
- `log win 250` / `log loss 50` – records results to memory.
- `help` – show hints.
- `quit` – exit.

## File Tree

```
app/
  main.py                # CLI chat
  core/
    intents.py
    nlp.py
    memory.py
    style.py
  picks/
    provider_base.py
    venice_provider.py
    prizepicks_provider.py
    sportsbook_validator.py
    trap_filters.py
    pick_engine.py
    parlay_builder.py
    bankroll.py
  api/
    server.py            # FastAPI endpoints
  data/
    sample_props.json
.env.example
requirements.txt
```

## Notes

- Real provider calls are **stubbed** but structured. If your env keys are present, you can implement the HTTP calls right in the provider files.
- The **tone** and **phrasing** are centralized in `core/style.py` so you can tune the voice easily.
- Memory persists to `app_memory.json` in project root.
