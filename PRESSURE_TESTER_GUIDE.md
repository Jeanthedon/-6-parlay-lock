# Smart Prop Validation Layer - System Pressure Tester

## Overview

The System Pressure Tester is an **end-to-end validation layer** that catches trap props BEFORE they reach your parlay builder. It detected and blocked the **John Bates 1.5 receptions trap** with 5 simultaneous flags:

- ✅ **DNP_LAST_GAME** - Did not play last game
- ✅ **LOW_SNAP_LOW_LINE_TRAP** - 18% snaps with 1.5 REC line
- ✅ **RECENT_FORM_TERRIBLE** - 0% hit rate over last 3 games
- ✅ **DEPTH_CHART_TRAP** - Depth rank 3 (TE3) with 12% routes
- ✅ **INJURY_DEPENDENCY** - Only performs when starter is out

## Quick Start

### 1. Test with Mock Data (Safe)
```bash
python system_pressure_tester.py --mode mock
```

This runs with built-in trap props (including John Bates) to verify the system works.

**Expected Output**:
```
===== SYSTEM PRESSURE TEST SUMMARY =====
Total reviewed: 3 | ✅ PASS: 1 | ⚠️  YELLOW: 1 | 🛑 BLOCK: 1

- John Bates REC 1.5: BLOCK
    · [BLOCK] DNP_LAST_GAME — John Bates did not play last game.
    · [BLOCK] LOW_SNAP_LOW_LINE_TRAP — Low snaps (18.0%) with 1.5 REC line → trap pattern.
    · [BLOCK] RECENT_FORM_TERRIBLE — Recent hit-rate 0% over last 3 → BLOCK.
    · [BLOCK] DEPTH_CHART_TRAP — Depth rank 3 with 12.0% routes → trap.
    · [BLOCK] INJURY_DEPENDENCY — Performance depends on teammate injury status.

🛑 PRESSURE TEST: BLOCK issues found (see report).
```

### 2. Wire to Your Live System
```bash
# Edit live_adapter.py to import your actual modules
# Then run:
python system_pressure_tester.py --mode live
```

## How It Stops Trap Props

### 8-Layer Validation Stack

#### 1. **DNP Detection** (`DNP_LAST_GAME`)
- **Rule**: If player did not play last game → BLOCK
- **Why**: Injury risk, coach decision, or inactive status
- **Example**: John Bates DNP last game

#### 2. **Low Snap + Low Line Trap** (`LOW_SNAP_LOW_LINE_TRAP`)
- **Rule**: Snap% < 30% + REC line ≤ 2.0 → BLOCK
- **Why**: Backup players (TE3, WR5, RB3) with limited opportunities
- **Example**: John Bates 18% snaps + 1.5 REC line

#### 3. **Recent Form Analysis** (`RECENT_FORM_TERRIBLE` / `RECENT_FORM_WEAK`)
- **Rule**: Hit rate < 20% over last N games → BLOCK
- **Rule**: Hit rate < 35% over last N games → YELLOW
- **Why**: Cold streak, role change, or matchup issues
- **Example**: John Bates 0% hit rate over last 3 games

#### 4. **Depth Chart Traps** (`DEPTH_CHART_TRAP`)
- **Rule**: Depth rank ≥ 3 + routes% < 25% → BLOCK
- **Why**: Limited usage despite being active
- **Example**: John Bates TE3 with 12% routes

#### 5. **Injury Dependency** (`INJURY_DEPENDENCY`)
- **Rule**: Only hits prop when starter is out → BLOCK
- **Why**: Performance tied to unpredictable event
- **Example**: John Bates only produces when TE1 is inactive

#### 6. **Sample Size Warnings** (`LOW_SAMPLE_SIZE`)
- **Rule**: Fewer than 3 recent games → YELLOW
- **Why**: Insufficient data for confident prediction
- **Example**: John Bates only 2 games played in last 5

#### 7. **Usage Volatility** (`VOLATILITY_EXTREME` / `VOLATILITY_HIGH`)
- **Rule**: Coefficient of variation (CV) ≥ 2.0 → BLOCK
- **Rule**: CV ≥ 1.0 → YELLOW
- **Why**: Boom/bust players with unpredictable usage
- **Example**: Recent targets: [2, 9, 1, 7, 0] = high CV

#### 8. **Thin Edge Detection** (`THIN_EDGE`)
- **Rule**: abs(projection - line) < 0.25 → YELLOW
- **Why**: Coin flip props with no real edge
- **Example**: Projection 3.6, line 3.5 = 0.1 edge

## Configuration

Edit `DEFAULT_RULES` in `system_pressure_tester.py`:

```python
DEFAULT_RULES = {
    # DNP blocking
    "block_on_dnp_last_game": True,
    
    # Snap/line trap detection
    "low_snap_threshold_pct": 30.0,          # Adjust strictness
    "low_line_threshold_rec": 2.0,
    "low_snap_low_line_severity": "BLOCK",   # "YELLOW" or "BLOCK"
    
    # Recent form thresholds
    "recent_hit_rate_yellow": 0.35,          # 35% hit rate
    "recent_hit_rate_block": 0.20,           # 20% hit rate
    
    # Depth chart
    "depth_chart_block_rank": 3,             # TE3/RB3/WR4
    "low_routes_threshold_pct": 25.0,
    
    # Sample size
    "min_games_for_confidence": 3,
    
    # Volatility
    "volatility_cv_yellow": 1.0,
    "volatility_cv_block": 2.0,
    
    # Edge requirement
    "min_abs_edge_for_confidence": 0.25,
}
```

## Output Files

### `pressure_test_report.csv`
Full validation report with all flags:

```csv
date,league,market,player,team,opponent,prop_type,line,pick,confidence,projection,edge,status,flags
2025-10-15,NFL,PrizePicks,John Bates,WAS,DAL,REC,1.5,over,66.0,2.30,0.80,BLOCK,BLOCK:DNP_LAST_GAME;BLOCK:LOW_SNAP_LOW_LINE_TRAP;BLOCK:RECENT_FORM_TERRIBLE;BLOCK:DEPTH_CHART_TRAP;BLOCK:INJURY_DEPENDENCY;YELLOW:LOW_SAMPLE_SIZE
2025-10-15,NFL,PrizePicks,Starter WR1,KC,BUF,REC,5.5,over,64.0,6.20,0.70,PASS,
```

### Terminal Output
Human-readable summary with actionable flags.

## Exit Codes

- **0**: All checks passed, safe to proceed
- **1**: BLOCK flags detected, DO NOT BET these props
- **2**: YELLOW flags detected (only with `--fail-on-yellow`)

## Integration Workflow

### Recommended CI/CD Pipeline

```bash
# 1. Run pressure test before generating parlays
python system_pressure_tester.py --mode live --fail-on-yellow
EXIT_CODE=$?

if [ $EXIT_CODE -eq 1 ]; then
    echo "❌ BLOCK flags detected - aborting parlay generation"
    exit 1
elif [ $EXIT_CODE -eq 2 ]; then
    echo "⚠️  YELLOW flags detected - proceed with caution"
fi

# 2. If passed, generate parlays (only PASS props included)
python optimized_6_parlay_system.py
```

### Manual Workflow

```bash
# Morning routine:
python system_pressure_tester.py --mode live

# Review pressure_test_report.csv
# Filter out BLOCK props manually if needed
# Run main system with clean data
python optimized_6_parlay_system.py
```

## Live Adapter Setup

Edit `live_adapter.py` to wire your system:

```python
class LiveAdapter(SystemAdapter):
    def fetch_live_props(self) -> List[Prop]:
        # Load from your CSV or API
        df = pd.read_csv("data/nfl_props.csv")
        
        # Add metadata from your sources:
        # - snap% from player_performance.csv
        # - routes% from route tracking
        # - depth rank from depth charts
        # - DNP status from injury reports
        # - recent hit rate from historical logs
        
        return props
    
    def predict(self, props: List[Prop]) -> List[Prediction]:
        # Run through your confidence calibration
        # Return predictions with projection, edge
        return predictions
    
    def build_parlays(self, picks: List[ValidatedPick]) -> Dict[str, Any]:
        # Only use PASS picks
        pass_picks = [p for p in picks if p.status == "PASS"]
        
        # Call your parlay builder
        # Report BLOCK/YELLOW as issues
        return {"parlays": parlays, "issues": issues}
```

Then update `system_pressure_tester.py` line 442:

```python
# Replace:
adapter = SystemAdapter()

# With:
from live_adapter import LiveAdapter
adapter = LiveAdapter()
```

## Metadata Requirements

For full validation, provide these fields in `Prop.meta`:

```python
meta = {
    # DNP detection
    "dnp_last_game": bool,
    
    # Snap/routes tracking
    "last_game_snap_pct": float,    # 0-100
    "last_game_routes_pct": float,  # 0-100
    
    # Depth chart
    "depth_chart_rank": int,        # 1, 2, 3, etc.
    
    # Recent form
    "recent_over_hits": int,        # Count of hits
    "recent_games_count": int,      # Games in sample
    
    # Usage volatility
    "recent_usage": List[int],      # [5, 2, 8, 1, 6]
    
    # Sample size
    "games_played_last5": int,
    
    # Injury dependency
    "only_hits_when_starter_out": bool,
}
```

## Advanced Usage

### Strict Mode (Fail on Yellows)
```bash
python system_pressure_tester.py --mode live --fail-on-yellow
```

Use in production to catch even minor concerns.

### Custom Rules
```python
# Edit DEFAULT_RULES in system_pressure_tester.py
# Or load from YAML:
import yaml
with open("validation_rules.yaml") as f:
    rules = yaml.safe_load(f)
tester = PressureTester(adapter, rules)
```

### Integration with CI/CD
```yaml
# .github/workflows/validate-props.yml
name: Validate Props
on: [push]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run pressure test
        run: python system_pressure_tester.py --mode live --fail-on-yellow
```

## Validation Flags Reference

| Flag Code | Severity | Trigger | Action |
|-----------|----------|---------|--------|
| `DNP_LAST_GAME` | BLOCK | Player DNP last game | Skip entirely |
| `LOW_SNAP_LOW_LINE_TRAP` | BLOCK | <30% snaps + ≤2.0 REC line | Skip entirely |
| `RECENT_FORM_TERRIBLE` | BLOCK | <20% hit rate | Skip entirely |
| `RECENT_FORM_WEAK` | YELLOW | <35% hit rate | Proceed cautiously |
| `DEPTH_CHART_TRAP` | BLOCK | Rank ≥3 + <25% routes | Skip entirely |
| `INJURY_DEPENDENCY` | BLOCK | Only hits when starter out | Skip entirely |
| `LOW_SAMPLE_SIZE` | YELLOW | <3 recent games | Reduce confidence |
| `VOLATILITY_EXTREME` | BLOCK | Usage CV ≥ 2.0 | Skip entirely |
| `VOLATILITY_HIGH` | YELLOW | Usage CV ≥ 1.0 | Proceed cautiously |
| `THIN_EDGE` | YELLOW | abs(edge) < 0.25 | Coin flip territory |
| `NO_PREDICTION` | BLOCK | System failed to predict | Skip entirely |

## Benefits vs Line Favorability Fix

The pressure tester **complements** the line favorability fix in `optimized_6_parlay_system.py`:

### Line Favorability Fix (Existing)
- **Scope**: Confidence calibration layer
- **Method**: Penalizes props with line ≤1.5 (-20 points)
- **Effect**: Lowers confidence, but prop may still pass tier thresholds
- **Example**: John Bates 74% → 67% (still above 70% tier)

### Pressure Tester (New)
- **Scope**: Pre-parlay validation layer
- **Method**: Multi-factor analysis with BLOCK/YELLOW flags
- **Effect**: Completely removes trap props from candidate pool
- **Example**: John Bates flagged with 5 BLOCK flags → never reaches parlay builder

**Combined Effect**: Double defense against trap props.

## Troubleshooting

### "No props fetched"
- Check CSV file path in `live_adapter.py`
- Verify data format matches expected columns

### "Insufficient PASS legs to form parlays"
- Too many props flagged BLOCK
- Lower validation strictness in `DEFAULT_RULES`
- Or expand prop sources to get more candidates

### Missing metadata warnings
- Validation skips checks when metadata unavailable
- Implement `_build_prop_metadata()` in `LiveAdapter`
- Load from your data sources (performance CSVs, APIs)

## Next Steps

1. **Test mock mode** to verify system works
2. **Edit live_adapter.py** with your data sources
3. **Add metadata fields** for full validation
4. **Run with --mode live** on real data
5. **Integrate into CI/CD** for automated checks

## Support

For issues or questions, review:
- `system_pressure_tester.py` - Main validation logic
- `live_adapter.py` - Integration template
- `pressure_test_report.csv` - Detailed flag analysis

The system is designed to be **defensive** - when in doubt, it flags props for review rather than letting traps through.
