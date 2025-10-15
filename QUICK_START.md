# 🚀 QUICK START GUIDE

## Run the System

### Basic Run (CSV Input)
```bash
python3 optimized_6_parlay_system.py deployment_results/sample_input.csv
```

### With Conversational CLI
```bash
python3 talk_to_system.py
```
Then type commands:
- `"what's hittin"` - Generate today's parlays
- `"bankroll"` - Check current bankroll
- `"kelly on"` - Enable Kelly sizing
- `"kelly off"` - Use fixed stakes
- `"log win LOCK1"` - Record win, update bankroll
- `"log loss LOCK2"` - Record loss
- `"quit"` - Exit

### Build NFL EV Parlays (3-5 legs)

- Inside the CLI, type: `build nfl parlays`
- The system will fetch NFL props (providers or `data/nfl_props.csv` fallback),
  apply the override engine, construct EV-ranked POWER/FLEX parlays with correlation
  guards and anchor rules, then save to:
  - `deployment_results/nfl_parlays_*.json`
  - `deployment_results/nfl_parlays_*.txt`

### Test Parlay Builder
```bash
python3 parlay_builder.py
```

### Test Override Engine
```bash
python3 confidence_override_engine.py
```

---

## What Each File Does

| File | Purpose |
|------|---------|
| `optimized_6_parlay_system.py` | **MAIN SYSTEM** - Generates 6 non-overlapping parlays with override engine |
| `confidence_override_engine.py` | Evaluates picks through 6 layers (weather, momentum, matchups, traps, variance, trust) |
| `parlay_builder.py` | Builds EV-optimized parlays with correlation guards and anchor logic |
| `talk_to_system.py` | Conversational CLI interface |
| `live_data_providers.py` | Aggregates props from Venice/PrizePicks/CSV |
| `bankroll_manager.py` | Tracks wins/losses, manages bankroll |

---

## System Flow

```
1. Load Data
   ↓
2. Apply Trap Filters (remove pitcher batting props, low confidence)
   ↓
3. Override Engine Evaluation (6-layer brain)
   ↓
4. Build 6 Parlays (zero overlap, confidence-weighted stakes)
   ↓
5. Export to CSV/JSON/TXT
```

---

## Override Engine Tags

- **🟢 GREEN** = Send it (certified, low variance, good matchup)
- **🟡 YELLOW** = Flex only (high variance, questionable)
- **🔴 RED** = Skip (trap line, bad weather, trust broken)

---

## Sample Output

```text
🧠 OVERRIDE ENGINE ACTIONS:
   ✅ BOOSTED Justin Steele strikeouts: GREEN (certified/low variance)
   ❌ SKIPPED Justin Steele pitching_outs: RED flag
   ⚠️  CAUTIOUS Cody Bellinger runs: YELLOW (high variance/questionable)

🔒 LOCK 1 - "THE FORTRESS" ($5.0 stake)
Combined Probability: 34.7%
1. Javier Assad         pitching_outs   O17.0  (79.0%) ✅
2. Cody Bellinger       total_bases     O2.0   (77.0%) ✅
3. Christopher Morel    total_bases     O2.0   (76.0%) ✅
4. Cody Bellinger       hits            O0.5   (75.0%) ✅
```

---

## Customize Override Data

Edit these files to tune the override brain:

### `data/override/weather_data.json`
```json
{
  "CHC@MIL-2025-10-12": {
    "wind": 8,
    "condition": "clear",
    "temp": 68
  }
}
```

### `data/override/player_history.json`
```json
{
  "Justin Steele": {
    "strikeouts": ["OVER", "OVER", "OVER"],
    "pitching_outs": ["OVER", "UNDER", "OVER"]
  }
}
```

### `data/override/trust_list.json`
```json
{
  "strikeouts": ["Justin Steele", "Gerrit Cole"],
  "hits": ["Shohei Ohtani", "Freddie Freeman"]
}
```

---

## Troubleshooting

### "Override data not found"

- Normal on first run
- System uses defaults if files missing
- Add your data to `data/override/` folder

### "Insufficient unique plays"

- Not enough props after filters
- Lower confidence thresholds in code
- Or accept fewer than 6 parlays

### "RED flag" removing good picks

- Check `sportsbook_lines.json` for trap detection
- Adjust thresholds in `confidence_override_engine.py`

---

## What's Next

1. **Wire parlay builder to main system**
2. **Add bankroll router** (Kelly/tiers per card)
3. **Build 3-leg Golden Ticket Generator** (50x low-overlap)
4. **Real-time override display** (color terminal output)
5. **CSV/JSON export for adaptive engine**

---

**You're ready to roll. Let's get it. 🔥**
