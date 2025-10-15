# ENTERPRISE SUITE INTEGRATION

## Overview
The enterprise suite utilities have been integrated into `optimized_6_parlay_system.py` to provide professional-grade validation, analytics, and reporting capabilities.

## Integrated Components

### 1. **Over/Under Decision Logic**
```python
def decide_over_under(player_name, stat_type, line, projection, min_edge=0.05)
```
- **Purpose**: Bias-protected decision-making for prop bets
- **Returns**: ("Over"|"Under"|"No Pick", confidence_fraction)
- **Min Edge**: Requires 5% edge minimum by default

### 2. **Basic Prop Validator**
```python
def validate_props_basic(raw_props, min_edge=0.05)
```
- **Purpose**: Validate and score props using over/under logic
- **Input**: List of prop dictionaries with player, stat_type, line, projection
- **Output**: List of validated props with 'pick' and 'confidence' added
- **Use Case**: Pre-filter props before main system processing

### 3. **Performance Analyzer Class**
```python
class PerformanceAnalyzer
```
- **Auto-initialized** when `use_advanced_risk=True`
- **Accessible via**: `system.performance_analyzer`

**Key Methods:**
- `calculate_metrics(period="all")` - Calculate performance metrics
  - Periods: "all", "daily", "weekly", "monthly"
  - Returns: hit_rate, ROI, total_profit, max_drawdown, CLV, avg_confidence

- `generate_performance_report(output_path=None)` - Generate text report
  - Auto-saves to: `reports/performance/performance_report_TIMESTAMP.txt`
  - Includes all time, 24hr, 7-day, and 30-day metrics

## Usage Examples

### Example 1: Using Over/Under Decider
```python
from optimized_6_parlay_system import decide_over_under

# Make a pick decision
pick, confidence = decide_over_under(
    player_name="Travis Kelce",
    stat_type="receiving_yards",
    line=72.5,
    projection=76.2,
    min_edge=0.05
)

print(f"{pick} with {confidence*100:.1f}% edge")
# Output: "Over with 5.1% edge"
```

### Example 2: Validate Props Before Processing
```python
from optimized_6_parlay_system import validate_props_basic

raw_props = [
    {
        "player": "Travis Kelce",
        "stat_type": "receiving_yards",
        "line": 72.5,
        "projection": 76.2
    },
    {
        "player": "Christian McCaffrey",
        "stat_type": "rushing_yards",
        "line": 82.0,
        "projection": 77.9  # Under - negative edge
    }
]

validated = validate_props_basic(raw_props, min_edge=0.05)
print(f"Passed validation: {len(validated)} props")
```

### Example 3: Generate Performance Report
```python
system = OptimizedSixParlaySystem(total_bankroll=10000.0, use_advanced_risk=True)

# After some betting activity...
if system.performance_analyzer:
    # Generate comprehensive report
    report_path = system.performance_analyzer.generate_performance_report()
    print(f"Report saved to: {report_path}")

    # Or get specific metrics
    daily_metrics = system.performance_analyzer.calculate_metrics("daily")
    print(f"Today's hit rate: {daily_metrics.get('hit_rate', 0):.1%}")
    print(f"Today's ROI: {daily_metrics.get('roi', 0):.1%}")
```

### Example 4: Full Integration Workflow
```python
# Initialize system with all enterprise features
system = OptimizedSixParlaySystem(total_bankroll=10000.0, use_advanced_risk=True)

# Check stop-loss before betting
if system.bankroll_manager:
    stop_loss = system.bankroll_manager.check_stop_loss()
    if any(stop_loss.values()):
        print("❌ Stop-loss triggered!")
        exit()

# Process props (existing system functionality)
# ... your normal parlay building code ...

# Generate performance report at end
if system.performance_analyzer:
    metrics = system.performance_analyzer.calculate_metrics("weekly")
    print(f"\n📊 Weekly Performance:")
    print(f"  Bets: {metrics.get('total_bets', 0)}")
    print(f"  Hit Rate: {metrics.get('hit_rate', 0):.1%}")
    print(f"  ROI: {metrics.get('roi', 0):.1%}")
    print(f"  Profit: ${metrics.get('total_profit', 0):.2f}")
```

## Data Files Used

### Performance History
- **Path**: `data/performance_history.csv`
- **Columns**: date, player, market, line, side, confidence, ev, stake, result, profit, bankroll, confidence_tier, opening_edge, closing_edge
- **Auto-created**: By BankrollManager when first bet is placed

### Bankroll State
- **Path**: `data/bankroll.json`
- **Structure**:
  ```json
  {
    "initial": 10000.0,
    "current": 10250.0,
    "last_updated": "2025-10-13T14:30:00"
  }
  ```

### Performance Reports
- **Path**: `reports/performance/performance_report_YYYYMMDD_HHMMSS.txt`
- **Auto-generated**: When `generate_performance_report()` is called
- **Contains**: All time, daily, weekly, and monthly metrics

## Metrics Calculated

### Hit Rate
- **Formula**: (Winning bets / Total bets)
- **Threshold**: 52%+ is profitable at -110 odds
- **Interpretation**: Higher is better

### ROI (Return on Investment)
- **Formula**: (Total profit / Total staked)
- **Threshold**: 5%+ is excellent
- **Interpretation**: Percentage return on all bets

### Max Drawdown
- **Formula**: Max decline from peak bankroll
- **Threshold**: <15% is healthy
- **Interpretation**: Risk exposure measure

### CLV (Closing Line Value)
- **Formula**: (Closing edge - Opening edge) / Opening edge
- **Threshold**: >2% indicates sharp play
- **Interpretation**: Line movement capture

### Average Confidence
- **Formula**: Mean confidence across all bets
- **Interpretation**: Portfolio aggressiveness

## Configuration

### Default Config (PerformanceAnalyzer)
```python
config = {
    "data_dir": "data",
    "report_dir": "reports/performance",
    "performance_history": "data/performance_history.csv",
    "bankroll_file": "data/bankroll.json",
    "min_samples_for_metrics": 5,
    "critical_metrics": {
        "hit_rate": {"threshold": 0.52, "direction": "above"},
        "roi": {"threshold": 0.05, "direction": "above"},
        "clv": {"threshold": 0.02, "direction": "above"},
        "max_drawdown": {"threshold": 0.15, "direction": "below"}
    }
}
```

### Custom Configuration
```python
custom_config = {
    "report_dir": "my_custom_reports",
    "min_samples_for_metrics": 10,
    "critical_metrics": {
        "hit_rate": {"threshold": 0.55, "direction": "above"},  # Higher bar
        "roi": {"threshold": 0.10, "direction": "above"}        # Higher ROI target
    }
}

analyzer = PerformanceAnalyzer(config=custom_config)
```

## Integration with Existing Features

The enterprise suite integrates seamlessly with:

1. **Priority #1 (Data Filtering)**: Validate props before filtering
2. **Priority #2 (Bias Tracking)**: Performance analytics complement bias detection
3. **Priority #3 (Mandatory Checks)**: Additional validation layer
4. **Priority #4 (Confidence Calibration)**: Metrics inform calibration adjustments
5. **Risk Management**: Performance data feeds stop-loss decisions

## Benefits

✅ **Professional Validation**: Industry-standard over/under logic
✅ **Comprehensive Analytics**: Track performance across multiple timeframes
✅ **Automated Reporting**: Generate reports on demand
✅ **Risk-Informed Decisions**: Metrics guide bankroll management
✅ **CLV Tracking**: Measure edge capture quality
✅ **Backward Compatible**: Works with or without advanced risk management

## Next Steps

1. **Run First Test**: Verify all components work together
2. **Generate Initial Report**: Baseline your performance
3. **Monitor Daily**: Review daily metrics for adjustments
4. **Optimize Thresholds**: Adjust min_edge based on CLV results
5. **Scale Gradually**: Increase stakes as positive ROI confirms edge

---

**Integration Complete** ✅
All enterprise suite utilities are now seamlessly integrated into your 6-parlay lock system.
