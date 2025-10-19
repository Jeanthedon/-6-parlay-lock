# 6 PARLAY LOCK SYSTEM - QUICK REFERENCE
**Last Updated:** October 17, 2025  
**Status:** Tasks 1-4 Complete ✅

---

## 🚀 QUICK START

```bash
# Run complete system (high-confidence + FLEX)
python3 run_the_best_system.py

# Expected output:
# - 3 high-confidence parlays ($11.50, 60%+ confidence)
# - 3 FLEX parlays ($3.55, 55-62% confidence)
# - Total: 6 parlays, $15.05 investment
```

---

## Performance Tracking (NEW - Task 5)

After betting day settles:

```bash
# List parlays from result file
python3 log_parlay_result.py deployment_results/THE_BEST_approved_*.json --list

# Log each parlay outcome (interactive)
python3 log_parlay_result.py deployment_results/THE_BEST_approved_*.json "THE FORTRESS" won
python3 log_parlay_result.py deployment_results/THE_BEST_approved_*.json "FLEX ELITE" lost

# View performance report
python3 log_parlay_result.py --report

# Generate visualization charts
python3 log_parlay_result.py --charts
```

**Output Files**:
- `data/performance_history.json` - Persistent parlay history
- `deployment_results/charts/*.png` - 4 visualization charts
- `deployment_results/performance_export.csv` - CSV export for analysis

**Tracked Metrics**:
- ROI by tier (high-confidence vs FLEX)
- Individual leg hit rates
- Confidence calibration accuracy
- Market performance breakdown
- Cumulative profit over time

## System Architecture

Two-tier structure:

**HIGH-CONFIDENCE TIER (Tasks 1-3)**
- Confidence: 58-65%+
- Legs: 4 fixed
- Stakes: $3-5 (based on tier)
- Output: 3 parlays, $11.50 total
- Philosophy: Quality over quantity, conviction betting

**FLEX TIER (Task 4)**
- Confidence: 55-62% (below median = moderate risk)
- Legs: 3-6 variable
- Stakes: $1-2 (dynamic based on quality)
- Output: 3 parlays, $3.55 total
- Philosophy: Calculated risks with proper sizing

---

## 🎯 DAILY OUTPUT

```
🔥 HIGH-CONFIDENCE (60%+)
THE FORTRESS        $5.00   15.5%   4 legs   [60-65% confidence]
MIXED EXCELLENCE    $3.50   12.4%   4 legs   [58-60% confidence]
THE PRODUCER        $3.00   12.5%   4 legs   [58-60% confidence]

💪 FLEX (55-62%)
FLEX ELITE          $1.35   14.8%   4 legs   [62% confidence]
FLEX STANDARD       $1.20    8.7%   5 legs   [61.4% confidence]
FLEX MOONSHOT       $1.00    5.1%   6 legs   [60.9% confidence]

💰 TOTAL: $15.05
```

---

## 🔧 KEY MODULES

### Core System Files

| File | Purpose | Lines |
|------|---------|-------|
| `run_the_best_system.py` | Main orchestrator | 320 |
| `optimized_6_parlay_system.py` | Parlay generator | 1496 |
| `the_best_v2_enforcer.py` | Quality enforcer | 346 |
| `automate_data_ingestion.py` | Live data API | 285 |
| `real_time_calibrator.py` | Learning system | 420 |
| `adaptive_thresholds.py` | Dynamic standards | 180 |
| `moderate_risk_tier.py` | FLEX tier builder | 460 |

### Data Flow

```
Phase 0: automate_data_ingestion.py
         ↓ (1413 props, 60-67% confidence)
Phase 1: optimized_6_parlay_system.py
         ↓ (6 preliminary parlays)
Phase 2: Convert format
         ↓
Phase 3A: enforce_global_zero_overlap()
         ↓
Phase 3B: the_best_v2_enforcer.py + adaptive_thresholds.py
         ↓ (3 high-confidence approved)
Phase 3C: moderate_risk_tier.py
         ↓ (3 FLEX parlays)
Output: 6 total parlays, deployment_results/
```

---

## 📈 CONFIDENCE TIERS

### High-Confidence System (60%+)
```
Tier 1: 65%+     (99 props)   → $5.00 stake
Tier 2: 63-65%   (128 props)  → $4.00 stake
Tier 3: 62-63%   (150 props)  → $3.50 stake
Tier 4: 61-62%   (290 props)  → $3.00 stake
Tier 5: 60.5-61% (350 props)  → $2.50 stake
Tier 6: 60-60.5% (400 props)  → $2.00 stake
```

### FLEX System (55-62%)
```
Tier 7: 61.5-62%   (247 props, 4 legs) → $1.35 avg
Tier 8: 61-61.5%   (243 props, 5 legs) → $1.20 avg
Tier 9: 60.5-61%   (392 props, 6 legs) → $1.00 avg
```

---

## 🛠️ CONFIGURATION

### Adjust High-Confidence Standards
```python
# In run_the_best_system.py, lines ~197
the_best = TheBestV2(
    min_individual_confidence=55.0,  # Lower = more parlays
    min_combined_probability=10.0,   # Lower = more parlays
    max_daily_parlays=3,             # Max approved
    use_adaptive_thresholds=True     # Dynamic adjustment
)
```

### Adjust FLEX Settings
```python
# In run_the_best_system.py, lines ~221
flex_system = ModerateRiskTier(
    min_confidence=55.0,  # Lower bound
    max_confidence=62.0,  # Upper bound (median)
    min_legs=3,           # Minimum
    max_legs=6,           # Maximum
    base_stake=1.0,       # Min stake
    max_stake=2.0         # Max stake
)
```

### Disable FLEX Tier
```python
# In run_the_best_system.py, comment lines ~210-244
# all_approved_parlays = approved_parlays  # Skip FLEX
```

---

## 📊 DATA MANAGEMENT

### Manual Data Refresh
```bash
python3 automate_data_ingestion.py
# Fetches latest NFL props from SportsDataIO API
# Saves to data/nfl_props.csv
```

### Setup Automatic Refresh (Daily Noon)
```bash
./setup_daily_refresh.sh
# Creates cron job: 0 12 * * * ...
# Logs to logs/data_refresh.log
```

### Check Data Quality
```bash
python3 adaptive_thresholds.py
# Shows: Pool quality (EXCELLENT/GOOD/AVERAGE/WEAK)
# Shows: Recommended thresholds
# Shows: Prop distribution
```

---

## 🔍 TESTING & VALIDATION

### Test Individual Components
```bash
# Test data ingestion
python3 automate_data_ingestion.py

# Test calibration system
python3 real_time_calibrator.py

# Test adaptive thresholds
python3 adaptive_thresholds.py

# Test FLEX tier
python3 moderate_risk_tier.py

# Test enforcer
python3 the_best_v2_enforcer.py
```

### Test Full System
```bash
# Complete pipeline
python3 run_the_best_system.py

# Check output files
ls -la deployment_results/THE_BEST_approved_*.json
```

### Run Health Check (If Available)
```bash
python3 system_health_check.py
# Verifies: Dependencies, data files, modules
```

---

## 📁 OUTPUT FILES

### JSON Output
```json
{
  "date": "2025-10-17T07:07:21",
  "high_confidence_count": 3,
  "flex_count": 3,
  "total_approved": 6,
  "rejected_count": 3,
  "total_stake": 15.05,
  "parlays": [...]
}
```

**Location:** `deployment_results/THE_BEST_approved_TIMESTAMP.json`

### CSV Output (If Generated)
- `deployment_results/real_names_betting_sheet.csv`
- Human-readable format for sportsbook entry

---

## 🎯 BETTING WORKFLOW

### 1. Generate Parlays
```bash
python3 run_the_best_system.py
```

### 2. Review Output
- Check console for approved parlays
- Review JSON file in `deployment_results/`
- Verify stakes and confidence levels

### 3. Place Bets
- Enter each parlay into sportsbook
- Use exact props (player, market, line, O/U)
- Confirm stakes match output

### 4. Log Results (Future - Task 2 Integration)
```python
# In talk_to_system.py
from real_time_calibrator import RealTimeCalibrator

calibrator = RealTimeCalibrator()
calibrator.record_parlay_outcome(
    parlay_name="THE FORTRESS",
    legs=[...],
    did_win=True
)
```

---

## 🚨 TROUBLESHOOTING

### No Parlays Generated
```bash
# Check data quality
python3 adaptive_thresholds.py
# If pool is WEAK, system may reject all parlays

# Lower thresholds temporarily
# Edit run_the_best_system.py, line ~197:
min_individual_confidence=50.0  # Was 55.0
```

### FLEX Parlays Not Appearing
```bash
# Verify FLEX pool size
python3 -c "
import pandas as pd
df = pd.read_csv('data/nfl_props.csv')
flex = df[(df['confidence'] >= 55) & (df['confidence'] < 62)]
print(f'FLEX pool: {len(flex)} props')
"
# Need 10+ props for FLEX tier
```

### Zero-Overlap Violations
```bash
# System auto-enforces, but to verify:
python3 -c "
import json
with open('deployment_results/THE_BEST_approved_LATEST.json') as f:
    data = json.load(f)
    all_keys = set()
    for p in data['parlays']:
        for leg in p['legs']:
            key = f\"{leg['player']}|{leg['market']}\"
            if key in all_keys:
                print(f'DUPLICATE: {key}')
            all_keys.add(key)
    print(f'Total unique: {len(all_keys)}')
"
```

---

## 📈 PERFORMANCE TRACKING (Task 5 - Future)

### Planned Features
- ROI analysis by tier (high-confidence vs FLEX)
- Hit rate tracking (actual vs predicted)
- Market performance breakdown
- Confidence calibration accuracy
- Matplotlib visualizations

### Manual Tracking (Current)
```bash
# Log results in spreadsheet
# Columns: Date, Parlay, Stake, Odds, Result, Profit/Loss
# Calculate: ROI, Hit Rate, Profit over time
```

---

## 🔐 API KEYS

### Required (.env file)
```bash
SPORTSDATAIO_API_KEY=6cf05a9f4a104a4f92c1e68b2e4d5096
SPORTSDATAIO_SEASON=2025
SPORTSDATAIO_WEEK=7
ODDS_API_KEY=c3d0c5677949d728f078bc79c75be9a2
```

### Optional
```bash
SPORTRADAR_API_KEY=...
RAPIDAPI_KEY=...
TELEGRAM_BOT_TOKEN=...
```

---

## 📋 TASK CHECKLIST

- [x] Task 1: Automated data ingestion
- [x] Task 2: Confidence calibration system
- [x] Task 3: Adaptive thresholds
- [x] Task 4: Moderate-risk tier (FLEX)
- [ ] Task 5: Performance dashboard
- [ ] Task 6: Integration tests

---

## 💡 KEY PRINCIPLES

1. **Zero Overlap:** No player appears twice across entire slate
2. **Quality Over Quantity:** Better to skip a day than bet garbage
3. **Tiered Risk:** High-confidence (76%) + FLEX (24%) = proper allocation
4. **Dynamic Standards:** Adapt to daily prop pool quality
5. **Bankroll Management:** Stake sizes match confidence levels
6. **Market Diversity:** Max 2 props per market type per parlay
7. **Prediction Balance:** Include both OVERS and UNDERS

---

## 🎯 SUPPORT

**Documentation:**
- `TASKS_1_2_3_COMPLETION_SUMMARY.md` - Tasks 1-3 details
- `TASK_4_COMPLETION_SUMMARY.md` - Task 4 details
- `.github/copilot-instructions.md` - Full system documentation

**Issues:**
- Check console output for error messages
- Review `logs/data_refresh.log` for API issues
- Verify data files exist in `data/` directory

---

*Last Updated: October 17, 2025*  
*System Version: Tasks 1-4 Complete*
