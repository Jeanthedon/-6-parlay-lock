# Bias Tracker - Priority #2 Complete ✅

## What This Does

The **Bias Tracker** automatically detects dangerous over/under betting bias in your NFL props **BEFORE** you place bets. This prevents the silent profit killer in sports betting: unconscious directional bias.

## 🚨 Critical Finding

Your current `nfl_props.csv` shows **100% OVER BIAS**:
- 927 props, ALL predicted OVER
- 0 UNDER predictions
- This is exactly why you need bias tracking!

## How It Works

### 1. **Integrated Into Your System**
Bias tracking runs automatically in `optimized_6_parlay_system.py`:
```python
# After loading props, before building parlays:
🔍 Checking for over/under bias...
✅ Bias Check: 45 overs / 43 unders (51.1%/48.9%) - BALANCED
```

### 2. **Multi-Level Bias Detection**
- **Global Level**: Checks overall over/under split (60/40 threshold)
- **Market Level**: Checks specific markets (pass_yards, receptions, etc.)
- **Historical Tracking**: Logs every slate for trend analysis

### 3. **Actionable Alerts**
When bias detected:
```
⚠️  BIAS ALERT: 🚨 OVER BIAS: 68.3% overs (threshold: 60%)
   Overs: 68 | Unders: 32 | Total: 100
   Consider flipping some OVER picks to UNDER

📊 Market-Level Bias:
   📊 pass_yards: 100.0% overs (15/15)
   📊 receptions: 75.0% overs (18/24)
```

## Quick Start

### Test Standalone
```bash
python3 bias_tracker.py
```

### Test With Your NFL Props
```python
from bias_tracker import BiasTracker
import pandas as pd

df = pd.read_csv('data/nfl_props.csv')
tracker = BiasTracker(threshold=0.60)

is_balanced, report = tracker.check_slate_bias(df)
tracker.check_market_bias(df)
```

### Integrated Usage (Already Enabled!)
Just run your normal system:
```bash
python3 optimized_6_parlay_system.py
```

Bias check runs automatically after loading data.

## Configuration

Adjust thresholds in `bias_tracker.py`:

```python
tracker = BiasTracker(
    threshold=0.60,    # 60/40 max ratio (adjust 0.55-0.65)
    min_samples=10     # Minimum props before checking
)
```

### Recommended Thresholds
- **Conservative**: 0.55 (55/45 split)
- **Balanced**: 0.60 (60/40 split) ← **Default**
- **Aggressive**: 0.65 (65/35 split)

## Historical Tracking

Every bias check is logged to `data/parlay_learning_history.json`:

```python
tracker.get_historical_bias_summary(days=30)
```

Returns:
```json
{
  "total_slates": 42,
  "over_biased_slates": 12,
  "under_biased_slates": 5,
  "balanced_slates": 25,
  "avg_over_percentage": 0.563,
  "bias_rate": 0.405
}
```

## Optional: Block on Critical Bias

Uncomment in `optimized_6_parlay_system.py` (line ~715):

```python
# Optional: Block on critical bias
if not is_balanced and bias_report.get('bias_severity') == 'HIGH':
    print("\n❌ CRITICAL BIAS DETECTED - System halted")
    print("   Review your picks and rerun when balanced")
    return
```

This **halts the system** if bias exceeds threshold, forcing manual review.

## What You Get

### ✅ Pre-Bet Alerts
Catches bias BEFORE you place bets

### ✅ Market-Specific Analysis
Shows which prop types have bias issues

### ✅ Historical Trends
Tracks if you consistently favor overs or unders

### ✅ Zero Maintenance
Runs automatically, no manual checks needed

### ✅ Lightweight Integration
~300 lines, no heavy dependencies

## Example Output

### Balanced Slate (Good)
```
✅ Bias Check: 45 overs / 43 unders (51.1%/48.9%) - BALANCED
```

### Biased Slate (Warning)
```
⚠️  BIAS ALERT: 🚨 OVER BIAS: 68.3% overs (threshold: 60%)
   Overs: 68 | Unders: 32 | Total: 100
   Consider flipping some OVER picks to UNDER

📊 Market-Level Bias:
   📊 pass_yards: 100.0% overs (15/15)
```

## Next Steps

1. **Fix Your Current Data**: Your `nfl_props.csv` has 100% over bias
   - Check your prop generation logic
   - Ensure both OVER and UNDER predictions are possible

2. **Run System**: Bias tracking now integrated automatically

3. **Review History**: After a few runs, check historical summary:
   ```python
   python3 -c "from bias_tracker import BiasTracker; t = BiasTracker(); print(t.get_historical_bias_summary())"
   ```

4. **Tune Threshold**: Adjust based on your risk tolerance

## Why This Matters

Even with perfect confidence scores, **unconscious bias destroys profitability**:
- Consistently picking overs → vulnerable when unders hit
- Market inefficiency exploitation requires balance
- Emotional/recency bias creeps into manual selection

**Bias tracking is your guardrail against this silent profit killer.**

## Files Created

- `bias_tracker.py` - Core bias detection engine (300 lines)
- `BIAS_TRACKER_README.md` - This documentation
- Integration in `optimized_6_parlay_system.py` (lines 619-720)

## Priority #2 Status: ✅ COMPLETE

The "Jeanthedon Bias Elimination Protocol" is now live and integrated into your NFL betting system.
