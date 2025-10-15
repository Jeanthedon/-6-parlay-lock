# Testing Framework Comparison

## Two Complementary Testing Systems

Your 6 Parlay Lock System now has **two testing frameworks** that work together to ensure production-quality betting picks:

---

## 1. Smart Prop Validation Layer
**File**: `system_pressure_tester.py` (original, 533 lines)

### Purpose
**Pre-production prop quality validation** - Catches trap props BEFORE they reach parlay builder

### Focus
Individual prop quality assessment

### When to Use
- **Production**: Before every parlay generation
- **Daily workflow**: Morning prop validation
- **CI/CD**: Block deployments with trap props

### What It Tests
✅ **8-Layer Validation**:
1. DNP last game
2. Low snap% + low line trap
3. Recent form (hit rate <20%)
4. Depth chart traps (TE3, WR5, RB3)
5. Injury dependency
6. Sample size warnings
7. Usage volatility
8. Thin edge detection

### Input
Real NFL/MLB props from your CSV files

### Output
- **PASS**: Clean prop, safe to bet
- **YELLOW**: Caution flag, manual review recommended
- **BLOCK**: Trap prop, skip entirely
- CSV report: `pressure_test_report.csv`
- Exit codes: 0 (PASS), 1 (BLOCK), 2 (YELLOW)

### Example Result
```
John Bates REC 1.5: BLOCK
  · [BLOCK] DNP_LAST_GAME
  · [BLOCK] LOW_SNAP_LOW_LINE_TRAP (18% snaps)
  · [BLOCK] RECENT_FORM_TERRIBLE (0% hit rate)
  · [BLOCK] DEPTH_CHART_TRAP (Rank 3, 12% routes)
  · [BLOCK] INJURY_DEPENDENCY
  · [YELLOW] LOW_SAMPLE_SIZE (2 games)
```

### Integration
```bash
# Morning routine
python system_pressure_tester.py --mode live
if [ $? -eq 0 ]; then
    python optimized_6_parlay_system.py
fi
```

### Success Metrics
- Trap props blocked: ✅ John Bates O1.5 (5 BLOCK flags)
- False positives: ❌ None (Starter WR1 passed)
- Yellow flags: ✅ Boom/Bust WR3 (thin edge warning)

---

## 2. Full System Pressure Tester
**File**: `full_system_pressure_tester.py` (NEW, 96 lines)

### Purpose
**Architecture resilience validation** - Ensures system won't crash under chaos

### Focus
End-to-end pipeline integrity

### When to Use
- **Development**: Daily during feature development
- **Regression testing**: Before merging PRs
- **Chaos engineering**: Weekly resilience checks

### What It Tests
🧪 **5 Chaos Types**:
1. **Data quality**: Typos (Pat Mahome), nulls (Josh Allen)
2. **Edge cases**: Zero lines (CMC O0.0), negative values
3. **Prediction variance**: Random confidence (55-95%)
4. **Override randomness**: Random keep/flip decisions
5. **Game outcomes**: Random hit/miss results

### Input
Mock chaos data (intentionally broken)

### Output
- Simulated parlays (PIX6 + 3-leg)
- Win/loss results
- Bankroll tracking
- CSV log: `pressure_test_log_YYYYMMDD.csv`

### Example Result
```
✔️ Props pulled with chaos injected.
📊 Predictions generated with variance.
🧠 Confidence override layer applied.
🧱 Built 2 3-leg parlays and 1 Pix6.
🎯 Fake results injected.
💰 Recap complete. Wins: 4/12 | New Bankroll: $60
```

### Integration
```bash
# Daily regression test
python3 full_system_pressure_tester.py
if [ $? -eq 0 ]; then
    echo "✅ No regressions detected"
fi
```

### Success Metrics
- Null handling: ✅ Josh Allen (None line)
- Typo handling: ✅ Pat Mahome
- Edge cases: ✅ CMC O0.0
- Variance: ✅ Confidence 55-95%
- Bankroll math: ✅ $60 (4 wins, 8 losses)

---

## Side-by-Side Comparison

| Feature | Smart Prop Validation | Full System Pressure Tester |
|---------|----------------------|----------------------------|
| **Purpose** | Prop quality filter | Architecture resilience |
| **Stage** | Pre-parlay (Layer 2) | Full pipeline (all layers) |
| **Data** | Real NFL/MLB props | Mock chaos data |
| **Chaos** | Real-world edge cases | Injected intentionally |
| **Output** | PASS/YELLOW/BLOCK flags | Simulated results + bankroll |
| **Exit codes** | 0/1/2 (CI/CD ready) | 0 (success/failure) |
| **Use case** | Production filtering | Development testing |
| **Frequency** | Before every parlay gen | Daily during development |
| **Integration** | With optimized_6_parlay_system.py | Standalone or integration |
| **Validates** | Prop quality (traps) | System resilience (crashes) |

---

## Recommended Workflow

### Development Phase
```bash
# 1. Test architecture resilience
python3 full_system_pressure_tester.py
# Expected: System handles chaos without crashing

# 2. Test with real data
python3 system_pressure_tester.py --mode live
# Expected: Trap props blocked, clean props pass

# 3. Generate parlays
python3 optimized_6_parlay_system.py
# Expected: 5-6 parlays with featured players
```

### Production Phase
```bash
# Morning routine
python3 system_pressure_tester.py --mode live --fail-on-yellow
if [ $? -eq 0 ]; then
    python3 optimized_6_parlay_system.py
else
    echo "⚠️  Validation issues - review report"
    cat pressure_test_report.csv
fi
```

### CI/CD Pipeline
```yaml
name: Parlay Generation
on: [push, schedule]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - name: Chaos test (architecture)
        run: python3 full_system_pressure_tester.py
      
      - name: Prop validation (quality)
        run: python3 system_pressure_tester.py --mode live --fail-on-yellow
      
      - name: Generate parlays
        run: python3 optimized_6_parlay_system.py
      
      - name: Archive results
        uses: actions/upload-artifact@v2
        with:
          name: parlays
          path: deployment_results/
```

---

## Which One Should You Use?

### Use Smart Prop Validation When:
- ✅ Generating parlays for real betting
- ✅ Filtering trap props (John Bates, backup TEs)
- ✅ Need BLOCK/YELLOW/PASS decisions
- ✅ Want CSV reports with flags
- ✅ Integrating with CI/CD (exit codes)

### Use Full System Pressure Tester When:
- ✅ Developing new features
- ✅ Testing architecture resilience
- ✅ Validating chaos handling (nulls, typos, edge cases)
- ✅ Regression testing before merges
- ✅ Want simulated end-to-end results

### Use Both When:
- ✅ **You want production-quality betting picks** (recommended)
- ✅ Building confidence in system reliability
- ✅ Continuous integration/delivery
- ✅ Historical trend analysis (win rates, resilience)

---

## Real-World Examples

### Example 1: John Bates Trap
**Smart Prop Validation**:
```
John Bates REC 1.5: BLOCK
  · [BLOCK] DNP_LAST_GAME
  · [BLOCK] LOW_SNAP_LOW_LINE_TRAP (18% snaps)
  · [BLOCK] RECENT_FORM_TERRIBLE (0% hit rate)
  · [BLOCK] DEPTH_CHART_TRAP (Rank 3, 12% routes)
  · [BLOCK] INJURY_DEPENDENCY
```

**Result**: ✅ Completely blocked from parlays

---

### Example 2: Josh Allen Null Line
**Full System Pressure Tester**:
```python
{"player": "Josh Allen", "line": None, "prop": "passing_yds"}
```

**Result**: ✅ System handled gracefully (no crash)

---

### Example 3: Pat Mahomes Typo
**Full System Pressure Tester**:
```python
{"player": "Pat Mahome", "line": 278.5, "prop": "passing_yds"}
```

**Result**: ✅ System accepted (fuzzy matching or no crash)

---

### Example 4: CMC Zero Line
**Full System Pressure Tester**:
```python
{"player": "Christian McCaffrey", "line": 0, "prop": "rush_tds"}
```

**Result**: ✅ Edge case processed successfully

---

## Benefits of Using Both

### Defense-in-Depth
1. **Full System Pressure Tester** → Validates architecture won't crash
2. **Smart Prop Validation** → Filters trap props before parlays
3. **Line Favorability Fix** → Penalizes low lines (in-system)
4. **Parlay Builder** → Zero overlap, market diversity

### Confidence Layers
- Architecture resilience: ✅ (chaos test)
- Prop quality: ✅ (validation layer)
- Line logic: ✅ (favorability fix)
- Parlay integrity: ✅ (builder logic)

### Historical Tracking
```bash
# Archive all logs
mkdir -p test_logs
mv pressure_test_log_*.csv test_logs/
mv pressure_test_report_*.csv test_logs/

# Compare over time
grep "New Bankroll" test_logs/pressure_test_log_*.csv
grep "BLOCK" test_logs/pressure_test_report_*.csv | wc -l
```

---

## Summary

| When | Tool | Purpose |
|------|------|---------|
| **Development** | Full System Pressure Tester | Validate resilience |
| **Production** | Smart Prop Validation | Filter trap props |
| **CI/CD** | Both | Automated quality gates |
| **Daily** | Smart Prop Validation | Morning prop checks |
| **Weekly** | Full System Pressure Tester | Regression testing |

**Recommendation**: Use **both** for production-quality betting picks with confidence in system reliability.

---

## Quick Commands

### Development Testing
```bash
python3 full_system_pressure_tester.py
```

### Production Validation
```bash
python3 system_pressure_tester.py --mode live
```

### Full Workflow
```bash
python3 full_system_pressure_tester.py && \
python3 system_pressure_tester.py --mode live && \
python3 optimized_6_parlay_system.py
```

---

**Status**: ✅ Both systems integrated and tested
**Next Steps**: Wire live_adapter.py to real data sources for production validation
