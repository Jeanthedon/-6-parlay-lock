# Historical Calibration System - Improvement Roadmap

## Current Status (v1.0)

✅ **What We Have:**
- Basic historical calibrator with 25 sample games
- Stat-type accuracy tracking (4 types)
- Simple multiplier generation (0.90x - 1.10x)
- Integration into main parlay system
- Market name normalization

⚠️ **Current Limitations:**
- **Sample size**: Only 25 games (statistically insignificant)
- **No context awareness**: Ignores weather, home/away, opponent strength
- **No difficulty tiers**: Treats "easy" and "hard" lines the same
- **Static weighting**: Week 1 = Week 7 importance
- **Broad categories**: All WRs treated identically

---

## Critical Gaps (Fix ASAP)

### 1. ❌ **Line Difficulty Tiers** (HIGHEST PRIORITY)

**Problem**: 
- Current system: 100% accurate on "Passing Yards"
- Reality: Might be 100% on EASY lines (season avg 300, line 250) but 30% on HARD lines (season avg 275, line 270)
- **This masks where system actually struggles**

**Solution**:
```python
# Categorize by line difficulty
difficulty_tiers = {
    'EASY': abs(season_avg - line) / line > 0.15,     # >15% difference
    'MODERATE': 0.05 < abs(season_avg - line) / line <= 0.15,  # 5-15%
    'HARD': abs(season_avg - line) / line <= 0.05     # <5% (coin flip)
}

# Track accuracy by difficulty
accuracy_by_difficulty = {
    'Passing Yards': {
        'EASY': 95% (19/20),      # System crushes these
        'MODERATE': 65% (13/20),  # Decent
        'HARD': 40% (8/20)        # Coin flip as expected
    }
}

# Apply multipliers ONLY to appropriate difficulty
# Don't boost confidence on HARD lines even if overall stat is strong
```

**Impact**: **HUGE** - Prevents overconfidence on close lines

**Implementation**: 1-2 hours

---

### 2. ❌ **Sample Size Validation** (CRITICAL)

**Problem**:
- 5/5 correct = 100% accuracy (looks amazing!)
- But 95% confidence interval: 48% - 100%
- **Statistically meaningless with <10 samples**

**Solution**:
```python
# Add confidence intervals
from scipy import stats

def calculate_confidence_interval(correct, total, confidence=0.95):
    """Calculate Wilson score interval"""
    if total < 10:
        return (0.0, 1.0)  # Too small to trust
    
    proportion = correct / total
    z = stats.norm.ppf((1 + confidence) / 2)
    # ... Wilson score formula
    
    return (lower_bound, upper_bound)

# Display in results
stats['Passing Yards'] = {
    'accuracy': 100.0,
    'correct': 5,
    'total': 5,
    'ci_lower': 48.0,  # 95% CI lower bound
    'ci_upper': 100.0,
    'reliability': 'LOW' if total < 20 else 'MEDIUM' if total < 50 else 'HIGH'
}

# Reduce multiplier for low-reliability stats
if reliability == 'LOW':
    multiplier = 1.00  # Don't boost/reduce on small samples
```

**Impact**: Prevents false confidence from small samples

**Implementation**: 30 minutes

---

### 3. ❌ **Context-Aware Calibration** (HIGH PRIORITY)

**Problem**:
- Treats all games identically
- Reality: Dome games vs outdoor rain games are different universes
- Home RBs vs away RBs have 15%+ performance gap

**Solution**:
```python
# Track accuracy by context
context_accuracy = {
    'Passing Yards': {
        'dome': 85% (17/20),
        'outdoor_clear': 75% (15/20),
        'outdoor_rain': 45% (9/20),  # System struggles here
        'home': 80% (24/30),
        'away': 65% (19/29)
    }
}

# Apply context multipliers
if weather == 'rain' and stat == 'Passing Yards':
    multiplier *= 0.90  # Reduce confidence in bad weather
if home_away == 'home' and stat == 'Rushing Yards':
    multiplier *= 1.05  # Boost home RBs
```

**Impact**: Accounts for real-world factors that affect accuracy

**Implementation**: 2-3 hours

---

### 4. ❌ **Recency Weighting** (MEDIUM PRIORITY)

**Problem**:
- Week 1 2024 game weighted same as Week 7 2024 game
- Reality: Recent games more predictive (injuries, form, scheme changes)

**Solution**:
```python
# Exponential decay weighting
def calculate_recency_weight(game_date, current_date, half_life_weeks=4):
    """More recent games weighted higher"""
    weeks_ago = (current_date - game_date).days / 7
    weight = 0.5 ** (weeks_ago / half_life_weeks)
    return weight

# Apply when calculating accuracy
weighted_accuracy = sum(correct * weight) / sum(weights)
# Instead of: correct / total
```

**Impact**: Prioritizes recent performance over stale data

**Implementation**: 1 hour

---

### 5. ❌ **Player-Level Calibration** (MEDIUM PRIORITY)

**Problem**:
- All QBs treated identically
- Reality: Mahomes is more consistent than rookie QB

**Solution**:
```python
# Track accuracy per player
player_accuracy = {
    'Patrick Mahomes': {
        'Passing Yards': 90% (18/20),  # Very predictable
        'reliability': 'HIGH'
    },
    'Rookie QB': {
        'Passing Yards': 55% (11/20),  # Volatile
        'reliability': 'LOW'
    }
}

# Use player multiplier if available (overrides stat multiplier)
if player in player_accuracy and player_accuracy[player]['reliability'] == 'HIGH':
    multiplier = player_accuracy[player]['multiplier']
```

**Impact**: Accounts for individual player consistency

**Implementation**: 2 hours

---

## Enhancement Opportunities

### 6. ⚠️ **Real Historical Data** (FOUNDATION)

**Current**: 25 sample games (fake data)
**Needed**: 100+ real 2024 NFL games

**Data Sources**:
- SportsDataIO API (paid, comprehensive)
- ESPN API (free, limited)
- NFL.com box scores (scraping)
- Stathead (paid, accurate)

**Implementation**: 
- Create data ingestion script
- Weekly auto-update cron job
- Data quality validation

**Priority**: HIGH (but time-consuming - 8+ hours)

---

### 7. ⚠️ **Confidence Calibration** (ADVANCED)

**Problem**:
- System predicts 80% confidence but only 60% accurate
- Confidence scores are miscalibrated

**Solution**:
```python
# Calibration curve
confidence_buckets = {
    '70-75%': actual_accuracy_71%,  # Close (well calibrated)
    '75-80%': actual_accuracy_68%,  # Overconfident
    '80-85%': actual_accuracy_75%   # Very overconfident
}

# Adjust confidence to match reality
calibrated_conf = calibrate_confidence(raw_conf, calibration_curve)
```

**Impact**: Makes confidence scores meaningful

**Implementation**: 3-4 hours

---

### 8. ⚠️ **Market Subcategories** (ENHANCEMENT)

**Problem**:
- "Receiving Yards" = all WRs/TEs
- Reality: WR1 vs WR3 have different predictability

**Solution**:
```python
# More granular categories
stat_subcategories = {
    'Receiving Yards': {
        'WR1': 75% accuracy (elite WRs),
        'WR2': 60% accuracy,
        'WR3': 45% accuracy (boom/bust),
        'TE': 70% accuracy (more consistent)
    }
}
```

**Impact**: Better precision on niche markets

**Implementation**: 2 hours

---

### 9. ⚠️ **Visualization Dashboard** (NICE TO HAVE)

**Create Charts**:
- Accuracy trend over time (improving or declining?)
- Stat type comparison bar chart
- Confidence vs actual scatter plot (calibration curve)
- Context heatmap (weather × stat type accuracy)

**Tools**: matplotlib, plotly, or Streamlit dashboard

**Impact**: Easier to spot patterns and issues

**Implementation**: 4-6 hours

---

### 10. ⚠️ **A/B Testing Framework** (VALIDATION)

**Purpose**: Prove calibration actually helps

**Process**:
```python
# Backtest simulation
results_without_calibration = simulate_parlays(df, use_calibration=False)
results_with_calibration = simulate_parlays(df, use_calibration=True)

# Compare
print(f"ROI without: {results_without_calibration['roi']}")
print(f"ROI with: {results_with_calibration['roi']}")
print(f"Improvement: {improvement}%")
```

**Impact**: Validates that all this work actually improves outcomes

**Implementation**: 3-4 hours

---

## Implementation Priority

### Phase 1: Critical Fixes (Week 1)
1. ✅ **Line Difficulty Tiers** (2 hours) - IMPLEMENTED NEXT
2. ✅ **Sample Size Validation** (30 min)
3. ✅ **Context-Aware Calibration** (3 hours)

**Goal**: Make current calibration statistically sound

---

### Phase 2: Real Data Foundation (Week 2)
4. ✅ **Gather Real Historical Data** (8 hours)
   - Fetch 2024 NFL Weeks 1-7 (100+ games)
   - Add to CSV with all context fields
5. ✅ **Recency Weighting** (1 hour)

**Goal**: Replace sample data with production-quality historical data

---

### Phase 3: Advanced Features (Week 3-4)
6. ✅ **Player-Level Calibration** (2 hours)
7. ✅ **Confidence Calibration** (4 hours)
8. ✅ **Market Subcategories** (2 hours)
9. ✅ **A/B Testing Framework** (4 hours)

**Goal**: Fine-tune and validate

---

### Phase 4: Polish (Week 5+)
10. ✅ **Visualization Dashboard** (6 hours)
11. ✅ **Automated Data Pipeline** (4 hours)
12. ✅ **Documentation Updates** (2 hours)

**Goal**: Production-ready, automated, maintainable

---

## Expected Impact

### Current System (v1.0)
- 358/927 props adjusted (38.6%)
- Sample data only (25 games)
- No context awareness
- **Estimated Accuracy**: Unknown (need more data)

### After Phase 1 (v1.1)
- Difficulty tier tracking
- Sample size warnings
- Context multipliers
- **Estimated Accuracy**: +5-10% (more selective)

### After Phase 2 (v1.5)
- Real historical data (100+ games)
- Recency weighting
- **Estimated Accuracy**: +10-15% (validated data)

### After Phase 3 (v2.0)
- Player-level precision
- Calibrated confidence
- Market subcategories
- **Estimated Accuracy**: +15-20% (fully optimized)

### After Phase 4 (v2.5)
- Automated pipeline
- Visual dashboards
- Production-ready
- **Estimated Accuracy**: Sustained +15-20% with continuous improvement

---

## Metrics to Track

**Accuracy Metrics**:
- Overall prediction accuracy (%)
- Accuracy by stat type
- Accuracy by difficulty tier
- Accuracy by context (weather, home/away)

**Reliability Metrics**:
- Sample size per stat type
- Confidence interval width
- Calibration curve (predicted vs actual)

**Business Metrics**:
- ROI with vs without calibration
- Win rate improvement
- Bankroll growth rate

---

## Next Immediate Action

**Start with Line Difficulty Tiers** (highest impact, 2 hours):
1. Modify `calculate_accuracy_by_stat()` to track difficulty
2. Update multiplier logic to account for difficulty
3. Display difficulty breakdown in results
4. Test with sample data
5. Commit and document

**This will immediately reveal**:
- Are we only winning "easy" props? (Problem!)
- Do we have edge on "hard" props? (Ideal!)
- Where is our actual predictive power?

---

*Last Updated: October 18, 2025*  
*Status: v1.0 → Planning v1.1 (Line Difficulty + Sample Size)*
