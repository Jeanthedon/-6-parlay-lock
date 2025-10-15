# 🔥 6-PARLAY LOCK SYSTEM - COMPLETE INTEGRATION

## System Overview
A fully integrated betting system with:
- **Confidence Override Engine**: 6-layer evaluation brain
- **EV-Optimized Parlay Builder**: Power vs Flex auto-selection
- **Trap Filters**: Remove pitcher props, high variance, low confidence
- **Conversational CLI**: Talk to your system naturally
- **Kelly Sizing**: Edge-based bankroll management
- **Live Data**: Venice/PrizePicks/CSV aggregation

---

## 🧠 CONFIDENCE OVERRIDE ENGINE

### Purpose
Catches what models miss: weather, momentum, matchups, trap lines, variance, trust.

### 6 Evaluation Layers

1. **Game Environment**
   - Bad weather (wind >15mph, rain/snow) → RED
   - Coors Field (altitude chaos) → YELLOW

2. **Momentum**
   - Hot streak (3+ straight overs) → GREEN
   - Cold streak (3+ straight unders) → YELLOW

3. **Matchup Logic**
   - Bad historical matchup → YELLOW
   - Elite defense vs offensive prop → YELLOW

4. **Trap Detection**
   - Line inflated >1.5 from Vegas → RED
   - Model under but books juice under → RED (trap overs)

5. **Variance Tagging**
   - High variance props (HRs, TDs) → YELLOW
   - Low variance props (hits, strikeouts) → GREEN

6. **Trust Certification**
   - CERTIFIED players (trust list) → GREEN
   - Non-certified + low confidence → YELLOW

### Override Tags
- **🟢 GREEN**: Send it (certified, low variance, good matchup)
- **🟡 YELLOW**: Caution (flex only, high variance, questionable)
- **🔴 RED**: Skip (trap line, bad weather, trust broken)

### Data Sources
- `data/override/weather_data.json` - Game weather/park factors
- `data/override/player_history.json` - Last N results per prop
- `data/override/matchup_data.json` - Matchup difficulty ratings
- `data/override/sportsbook_lines.json` - Vegas lines + juice flags
- `data/override/trust_list.json` - Certified players per prop type

### Integration
- Called in `select_plays_for_tier()` during parlay building
- Adjusts confidence: GREEN +5%, YELLOW -3%, RED = skip
- Prints override actions: ✅ BOOSTED, ⚠️ CAUTIOUS, ❌ SKIPPED

---

## 🎯 PARLAY BUILDER

### Purpose
Build EV-optimized parlays with correlation guards and anchor logic.

### Leg Dataclass (20+ fields)
```python
@dataclass(frozen=True)
class Leg:
    player, team, game_id
    prop_type, side, line
    venice_conf, model_projection, edge, book_diff
    override, variance, trust_tier
    flags, stadium, opponent
```

### Payout Schemes

**POWER PARLAYS** (all-or-nothing)
- 2-leg: 3x
- 3-leg: 5x
- 4-leg: 10x
- 5-leg: 10x
- 6-leg: 25x

**FLEX PARLAYS** (partial hit insurance)
- 3-leg: 5x all hit, 1.5x 2/3 hit
- 4-leg: 10x all hit, 2.5x 3/4 hit, 0.5x 2/4 hit
- 5-leg: 20x all hit, 4x 4/5 hit, push 3/5 hit

### Probability Calibration
- Base: Venice confidence
- GREEN boost: +5% hit prob
- YELLOW penalty: -4% hit prob
- CERTIFIED boost: +2% hit prob
- High variance penalty: -3% hit prob
- Trap line penalty: -5% hit prob

### Correlation Guards
1. **Forbid same player** (obvious overlap)
2. **Block obvious pairs** (QB pass + WR rec same team/game)
3. **Max 2 legs per game** (diversification)
4. **Inverse correlation** (pitcher K + batter K same game)

### Anchor Logic
- **Require ≥1 CERTIFIED leg per parlay** (trust anchor)
- Certified players from trust list
- Prevents speculative-only parlays

### EV Calculation

**Power EV**
```
EV = (prob_all_hit * payout) - stake
```

**Flex EV** (binomial approximation)
```
EV = Σ(prob_scenario * partial_payout) - stake
```

### Output
- Sorted by EV (descending), then avg confidence
- Top N parlays printed with override/trust icons
- ✅ GREEN, ⚠️ YELLOW, 🏆 CERTIFIED, ⭐ PROVEN

---

## 🚨 TRAP FILTERS

### Applied in `filter_bad_props()`

1. **Pitcher Batting Props**
   - Remove hits, home_runs, RBI, runs, total_bases for pitchers
   - Pitchers identified by having strikeouts or pitching_outs props

2. **High Variance / Low Confidence**
   - Remove props with confidence <55%
   - Remove high variance props (HRs) if confidence <70%

3. **All OVER Bias Check**
   - Warns if 100% OVER picks (bias detection)

---

## 💰 KELLY SIZING

### Formula
```
stake = (edge / 10) * base_unit
```
- Capped at 0.5x to 2.0x base unit
- Edge = confidence - 50 (simple proxy)

### Toggle
- `use_kelly_sizing = True/False` in system init
- Default: Fixed stakes [$7, $4, $3.5, $3, $2.5]

---

## 🗣️ CONVERSATIONAL CLI

### Commands (talk_to_system.py)
- `"what's hittin"` - Generate parlays
- `"bankroll"` - Check current bankroll
- `"kelly on/off"` - Toggle Kelly sizing
- `"log win/loss"` - Record result, update bankroll
- `"quit"` - Exit

### Response Tone
- User's voice (casual, confident)
- Uses `core_style.py` for tone wrapping
- Memory persisted in `app_memory.json`

---

## 📊 LIVE DATA PROVIDERS

### Aggregator (`live_data_providers.py`)
- **VeniceProvider** - Venice API (primary)
- **PrizePicksProvider** - PrizePicks API
- **UnderdogProvider** - Underdog API
- **CSVProvider** - Fallback to CSV file

### Fetch Order
1. Try Venice (if API key)
2. Try PrizePicks (if API key)
3. Try Underdog (if API key)
4. Fall back to CSV

---

## 📁 FILE STRUCTURE

```
6 parlay lock /
├── optimized_6_parlay_system.py    # Core system (✅ integrated)
├── confidence_override_engine.py   # Override brain (✅ created)
├── parlay_builder.py               # EV optimizer (✅ created)
├── talk_to_system.py               # Conversational CLI
├── live_data_providers.py          # Data aggregation
├── bankroll_manager.py             # Bankroll tracking
├── core_nlp.py                     # Intent parsing
├── core_style.py                   # Tone wrapping
├── core_memory.py                  # JSON persistence
├── data/
│   └── override/
│       ├── weather_data.json       # Game weather (✅ created)
│       ├── player_history.json     # Recent results (✅ created)
│       ├── matchup_data.json       # Matchup ratings (✅ created)
│       ├── sportsbook_lines.json   # Vegas lines (✅ created)
│       └── trust_list.json         # Certified players (✅ created)
└── deployment_results/
    ├── real_names_betting_sheet.csv
    ├── parlay_locks_*.json
    └── summary_report_*.txt
```

---

## ✅ CURRENT STATUS

### COMPLETED
1. ✅ Full sports_dukes integration (6 steps)
2. ✅ Confidence override engine created + integrated
3. ✅ Parlay builder created + tested
4. ✅ Sample override data files created
5. ✅ Trap filters working (removed 6 bad props in test)
6. ✅ System compiles and runs successfully

### TESTED
- ✅ Override engine evaluation: GREEN/YELLOW/RED tagging
- ✅ Parlay builder EV calculation: $2.27 best flex parlay
- ✅ Correlation guards: No same player, max 2 per game
- ✅ Anchor logic: Requires ≥1 CERTIFIED per parlay
- ✅ End-to-end: Generated 3 parlays with override actions

---

## 🚀 NEXT STEPS (USER REQUESTED)

### Immediate
1. **Wire parlay builder to main system**
   - Add `build_parlays()` export function
   - Integrate with `talk_to_system.py`
   - Add "build parlay" CLI command

2. **Bankroll Router**
   - Kelly/tiers sizing per card automatically
   - Route stake based on EV + confidence

3. **3-Leg Golden Ticket Generator**
   - 50 diversified 3-leggers
   - Low overlap (max 2x per player)
   - Quick-fire mode for volume

4. **CSV/JSON Export**
   - Export parlays for logs
   - Feed to adaptive engine
   - Track performance over time

5. **Real-time Override Display**
   - Color-coded terminal output
   - Override reasons shown
   - Flag breakdown per pick

6. **Parlay Filtering in CLI**
   - Filter by min EV
   - Filter by override (all GREEN only)
   - Filter by certified count

---

## 🧪 TEST RESULTS

### Last Run (optimized_6_parlay_system.py)
```
✅ Loaded 25 plays from sample_input.csv
   🚫 Removed 3 pitcher batting props
   🚫 Removed 3 high variance/low confidence props
   ✅ Filtered: 25 → 19 props (6 removed)

🧠 OVERRIDE ENGINE ACTIONS:
   ✅ BOOSTED Justin Steele strikeouts: GREEN (certified/low variance)
   ❌ SKIPPED Justin Steele pitching_outs: RED flag
   ✅ BOOSTED Javier Assad pitching_outs: GREEN (certified/low variance)
   ⚠️  CAUTIOUS Cody Bellinger runs: YELLOW (high variance/questionable)

Generated 3 solid parlays:
   LOCK 1: $5.0 stake | 34.7% combined
   LOCK 2: $4.0 stake | 28.8% combined
   LOCK 3: $3.5 stake | 25.8% combined
```

### Parlay Builder Test
```
🎯 Building parlays from 3 eligible legs
   Evaluating 2-leg combinations...
   Evaluating 3-leg combinations...
✅ Generated 4 valid parlays

Top Parlay: FLEX 3-LEG
   EV: $2.27 | Avg Conf: 78.3% | Certified: 2
```

---

## 📖 USER PHILOSOPHY

> "Bet your 85% BIGGER than 71%"

This system enforces that through:
1. **Confidence-weighted stakes** (higher confidence = higher stake)
2. **Override boost** (GREEN = +5% confidence, YELLOW = -3%)
3. **Kelly sizing** (edge-based stake calculation)
4. **EV optimization** (best EV parlays bubble to top)
5. **Anchor requirement** (≥1 CERTIFIED per parlay = quality gate)

---

## 💡 INTEGRATION SUMMARY

The override engine is now **live** in the main system:
- Every pick goes through 6-layer evaluation
- RED flags skip picks entirely
- YELLOW flags mark as flex-only
- GREEN flags boost confidence +5%

The parlay builder is **ready** for integration:
- EV-ranked power/flex combos
- Correlation protection
- Anchor requirements enforced
- Override tags displayed with icons

**Both compile successfully. Ready for next phase.**
