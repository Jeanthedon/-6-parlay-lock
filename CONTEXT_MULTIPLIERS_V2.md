# Context Multipliers v2.1 - Accurate System Predictions

## Overview
Generated accurate context multipliers based on **system prediction accuracy** (not just CSV actuals).

**Date**: October 18, 2025  
**Sample Size**: 68 props (2025 NFL Week 7)  
**Overall System Accuracy**: 52.9%  
**Data Source**: `data/nfl_2025_expanded_week7.csv`  
**Output**: `data/override/context_multipliers_manual.json`

## Key Improvements from v1.0

### v1.0 Issues (FIXED)
- ❌ Used CSV actuals vs lines (always "correct" in hindsight)
- ❌ Showed 100% accuracy across all contexts (unrealistic)
- ❌ Only 26 props with 4 stat types
- ❌ No sample size warnings

### v2.1 Features
- ✅ Compares **system predictions** to actual results
- ✅ Shows realistic accuracy (0%-100% range)
- ✅ 68 props with 9 stat types (expanded dataset)
- ✅ Sample size warnings for contexts with <3 samples
- ✅ Tiered multiplier system (0.30x danger → 1.20x boost)

## Stat Type Coverage (9 Total)

| Stat Type | Sample Size | System Accuracy | Coverage |
|-----------|-------------|-----------------|----------|
| **Pass Completions** | 11 | 72.7% | ✅ Good |
| **Pass TDs** | 7 | 0.0% | 🚨 DANGER |
| **Passing Yards** | 5 | 60.0% | ⚠️ Small |
| **Rec TDs** | 3 | 100.0% | ⚠️ Small |
| **Rec Targets** | 9 | 44.4% | ✅ Good |
| **Receiving Yards** | 9 | 33.3% | ✅ Good |
| **Receptions** | 11 | 27.3% | ✅ Good |
| **Rush TDs** | 4 | 100.0% | ⚠️ Small |
| **Rushing Yards** | 9 | 88.9% | ✅ Good |

## Multiplier Tier System

```
Accuracy    Multiplier   Interpretation
--------    ----------   --------------
≥80%        1.20x        🚀 Strong boost (prioritize)
≥70%        1.15x        ✅ Good boost
≥60%        1.05x        ➡️ Slight boost
≥50%        1.00x        ➡️ Neutral
≥40%        0.85x        ⚠️ Penalty
≥20%        0.65x        ⚠️ Strong penalty
>0%         0.50x        🚨 Very strong penalty
0%          0.30x        🚨 DANGER - avoid!
```

**Small Sample Handling (<3 samples)**:
- Conservative multipliers: 1.10x (boost), 1.00x (neutral), 0.85x (penalty)
- Prevents overconfidence on limited data

## Danger Zones (Avoid These)

| Context | Accuracy | Multiplier | Sample Size |
|---------|----------|------------|-------------|
| **Rec Targets away** | 0.0% | 0.30x | 3 |
| **Receptions in rain** | 0.0% | 0.30x | 3 |
| **Receptions home** | 14.3% | 0.50x | 7 |
| **Pass TDs in clear** | 0.0% | 0.30x | 4 |
| **Pass TDs home** | 0.0% | 0.30x | 5 |
| **Receiving Yards in clear** | 25.0% | 0.65x | 4 |
| **Receiving Yards away** | 25.0% | 0.65x | 4 |

**Takeaway**: System struggles with receiving props (especially in rain) and Pass TDs in all contexts.

## Boost Zones (Target These)

| Context | Accuracy | Multiplier | Sample Size |
|---------|----------|------------|-------------|
| **Rush TDs home** | 100.0% | 1.20x | 4 ✅ |
| **Rushing Yards in rain** | 100.0% | 1.20x | 3 ✅ |
| **Rushing Yards in clear** | 80.0% | 1.20x | 5 ✅ |
| **Rushing Yards home** | 88.9% | 1.20x | 9 ✅ |
| **Pass Completions in clear** | 85.7% | 1.20x | 7 ✅ |
| **Pass Completions away** | 85.7% | 1.20x | 7 ✅ |

**Takeaway**: System excels at rushing props (especially home games) and pass completions in clear weather away.

## Weather Breakdown

### Dome (30 props)
- **Best**: Rec TDs (100%, 2/2), Pass Completions (67%, 2/3)
- **Worst**: Pass TDs (0%, 0/2), Receptions (33%, 1/3)

### Clear (27 props)
- **Best**: Rush TDs (100%, 1/1), Rushing Yards (80%, 4/5), Pass Completions (86%, 6/7)
- **Worst**: Pass TDs (0%, 0/4), Rec Targets (0%, 0/1), Receiving Yards (25%, 1/4)

### Rain (11 props)
- **Best**: Rush TDs (100%, 1/1), Rushing Yards (100%, 3/3)
- **Worst**: Pass Completions (0%, 0/1), Rec Targets (0%, 0/1), Receptions (0%, 0/3)

## Location Breakdown

### Home (39 props)
- **Best**: Rush TDs (100%, 4/4), Rushing Yards (89%, 8/9), Rec TDs (100%, 2/2)
- **Worst**: Pass TDs (0%, 0/5), Receptions (14%, 1/7)

### Away (29 props)
- **Best**: Rush TDs (no data), Rec TDs (100%, 1/1), Pass Completions (86%, 6/7)
- **Worst**: Pass TDs (0%, 0/2), Rec Targets (0%, 0/3), Receiving Yards (25%, 1/4)

## Integration Status

### Files Updated
- ✅ `generate_accurate_context_multipliers.py` - New script (replaces old logic)
- ✅ `data/override/context_multipliers_manual.json` - Updated with v2.1 data
- ✅ `confidence_override_engine.py` - Already integrated (uses context multipliers)
- ✅ `optimized_6_parlay_system.py` - Already integrated (calls override engine)

### How It Works
1. System loads props from `nfl_props.csv`
2. For each prop, `confidence_override_engine.py` calls `apply_context_adjustment()`
3. Looks up multiplier from `context_multipliers_manual.json` based on:
   - Stat type (e.g., "Rushing Yards")
   - Weather (e.g., "rain")
   - Location (e.g., "home")
4. Applies multiplier to base confidence:
   - Example: 70% base × 1.20x (rain rush yards) = 84% final confidence
   - Example: 70% base × 0.30x (rain receptions) = 21% final confidence (filtered out)

## Usage Notes

1. **Missing contexts default to 1.0x (neutral)** - No adjustment if stat/weather/location combo not in JSON
2. **Small sample warnings** - Contexts with <3 samples show `"sample_warning": true`
3. **Version tracking** - JSON includes `version`, `last_updated`, `overall_accuracy`, `sample_size`
4. **Recency** - Based on Week 7 data; update weekly with new game results

## Next Steps

### Immediate (Done)
- ✅ Fix multiplier calculation to use system predictions
- ✅ Expand dataset from 26 to 68 props
- ✅ Add TDs, Completions, Targets stat types
- ✅ Add sample size warnings

### Short-term (To Do)
- [ ] **Weekly Automation** - Auto-update multipliers as games complete
- [ ] **Expand to Weeks 1-7** - Gather 400-500 props for better accuracy
- [ ] **Recency Weighting** - Give more weight to recent weeks
- [ ] **API Integration** - Fetch live data instead of manual CSV

### Long-term (Future)
- [ ] **Multi-season data** - Combine 2024 + 2025 data for larger sample sizes
- [ ] **Player-specific adjustments** - Track player context performance
- [ ] **Opponent adjustments** - Factor in defense rankings
- [ ] **Line movement tracking** - Detect sharp money

## Example Adjustments

### Scenario 1: Rushing Yards (Home, Rain)
```
Base confidence: 70%
Weather multiplier: 1.20x (rain, 100% accuracy, 3/3)
Location multiplier: 1.20x (home, 89% accuracy, 8/9)
Combined: 70% × 1.20 × 1.20 = 100.8% → capped at 95%
Final: 95% confidence (prioritize in parlays)
```

### Scenario 2: Receptions (Home, Rain)
```
Base confidence: 70%
Weather multiplier: 0.30x (rain, 0% accuracy, 0/3)
Location multiplier: 0.50x (home, 14% accuracy, 1/7)
Combined: 70% × 0.30 × 0.50 = 10.5%
Final: 10.5% confidence (filter out - below 55% threshold)
```

### Scenario 3: Pass Completions (Away, Clear)
```
Base confidence: 70%
Weather multiplier: 1.20x (clear, 86% accuracy, 6/7)
Location multiplier: 1.20x (away, 86% accuracy, 6/7)
Combined: 70% × 1.20 × 1.20 = 100.8% → capped at 95%
Final: 95% confidence (prioritize in parlays)
```

## Validation

### Before v2.1 (OLD)
```
All contexts: 100% accuracy (unrealistic)
All multipliers: 1.20x (no differentiation)
Sample size: 26 props (too small)
Stat types: 4 (limited coverage)
```

### After v2.1 (NEW)
```
Context accuracy: 0%-100% range (realistic)
Multipliers: 0.30x-1.20x (proper tiering)
Sample size: 68 props (improved)
Stat types: 9 (comprehensive)
Danger zones identified: 7 contexts with 0-25% accuracy
Boost zones identified: 6 contexts with 80-100% accuracy
```

## Files Reference

- **Generator**: `generate_accurate_context_multipliers.py`
- **Data Source**: `data/nfl_2025_expanded_week7.csv`
- **Calibration Results**: `data/historical_calibration_results_20251018_212114.json`
- **Output**: `data/override/context_multipliers_manual.json`
- **Integration**: `confidence_override_engine.py` → `optimized_6_parlay_system.py`

---

**Status**: ✅ PRODUCTION READY  
**Version**: 2.1  
**Last Updated**: October 18, 2025  
**Next Update**: Weekly (after game results)
