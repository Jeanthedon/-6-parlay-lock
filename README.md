# 6 Parlay Lock System 🎯

A professional sports betting parlay system with conviction-based betting principles. Generate strategically-weighted parlays with zero overlap, automatic bias detection, and full transparency.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🌟 Features

### Core System
- **Zero Overlap Guarantee** - Each pick appears in exactly ONE parlay (no hedging fear)
- **Conviction Betting** - Higher confidence = higher stake ($5 → $2 based on tier)
- **Automatic Bias Detection** - Prevents 100% OVER/UNDER slates (auto-balances to 55%/45%)
- **Full Transparency** - See source values, confidence adjustments, and prediction changes
- **Market Diversity** - Max 2 props per market type per parlay
- **6-Layer Override Engine** - Weather, Momentum, Matchups, Traps, Variance, Trust

### PIX6 Builder (NEW!)
- **Anchor-Skill-Trigger Strategy** - 6-leg parlays with strategic tag-based selection
- **6 Strategic Tags**: matchup, line_discrepancy, momentum, reversal, trend, instinct
- **Kelly-lite Sizing** - Stakes adjust based on confidence ($2-5)

### Smart Prop Validation Layer (NEW! 🛡️)
- **8-Layer Trap Detection** - Catches bad picks BEFORE they reach parlay builder
- **John Bates Test Case** - Detected O1.5 REC trap with 5 simultaneous BLOCK flags:
  - DNP last game
  - Low snaps (18%) + low line (1.5)
  - 0% recent hit rate
  - TE3 depth rank + 12% routes
  - Injury-dependent performance
- **Severity Levels**: BLOCK (skip entirely) or YELLOW (proceed with caution)
- **CSV Reports** - Full validation logs with all flags
- **Exit Codes** - CI/CD integration ready (0=PASS, 1=BLOCK, 2=YELLOW)

### Full System Pressure Tester (NEW! 🧪)
- **Chaos Engineering** - Validates architecture integrity with injected edge cases
- **5 Chaos Types**: Data quality (typos, nulls), edge cases (zero lines), prediction variance, random overrides, simulated outcomes
- **End-to-End Pipeline** - Tests: prop intake → model → override → parlay building → results tracking
- **Real-World Edge Cases**: Pat Mahome typo, Josh Allen null line, CMC O0.0 rush TDs
- **CSV Logs** - Complete audit trail with all picks, predictions, overrides, and results
- **Development Tool** - Run daily to catch regressions, validate resilience

### Conversational Interface
- Natural language commands: `"what's hittin today NFL"`
- Bankroll tracking with win/loss logging
- Kelly sizing toggle
- Multiple parlay strategies (6-lock, EV-ranked, PIX6)

## 📊 System Output Example

```
🔒 LOCK 1 - "THE CRUSHER" ($4.0 stake)
Combined Probability: 34.0%
------------------------------------------------------------
1. John Bates               Receptions           O1.5    (87.7%)
2. Keon Coleman             Receptions           O2.5    (85.5%)
3. D.J. Moore               Rush Yards           O24.5   (64.7%)
4. Bijan Robinson           Rush+Rec TDs         U1.5    (70.0%)

💰 TOTAL INVESTMENT: $15.00
🎲 Total Parlays: 5
🔥 Zero overlap - each pick used strategically once
```

### Transparency Output (CSV)
```csv
player,market,line,prediction,confidence,source_confidence,confidence_delta,pred_changed
John Bates,receptions,1.5,OVER,87.7%,74.0%,+13.7%,
Kyle Pitts,receiving yards,19.5,UNDER,70.0%,70.0%,+0.0%,✓
```

## 🚀 Quick Start

### Prerequisites
```bash
Python 3.8+
pandas
numpy
python-dotenv
```

### Installation
```bash
# Clone the repository
git clone https://github.com/yourusername/6-parlay-lock.git
cd 6-parlay-lock

# Install dependencies
pip install -r requirements.txt

# Run health check
python3 system_health_check.py
```

### Basic Usage

#### 1. Generate 6 Parlays (Main System)
```bash
python3 optimized_6_parlay_system.py
```

**Output**:
- `deployment_results/real_names_betting_sheet.csv` - Spreadsheet format
- `deployment_results/parlay_locks_TIMESTAMP.json` - Full JSON
- `deployment_results/summary_report_TIMESTAMP.txt` - Human-readable

#### 2. Conversational Interface
```bash
python3 talk_to_system.py
```

**Commands**:
```
> what's hittin today NFL     # Generate 6 locks
> build nfl parlays            # EV-ranked 3-5 leg parlays
> pix6                         # 6-leg Anchor-Skill-Trigger
> bankroll                     # Check status
> log win 250                  # Record result
> quit                         # Exit
```

#### 3. PIX6 Strategy
```bash
python3 pix6_builder.py  # Standalone test
# OR
python3 talk_to_system.py
> pix6
```

## 📁 Project Structure

```
6-parlay-lock/
├── optimized_6_parlay_system.py  # Main 6-parlay generator (1392 lines)
├── pix6_builder.py                # PIX6 Anchor-Skill-Trigger (304 lines)
├── talk_to_system.py              # Conversational CLI
├── confidence_override_engine.py  # 6-layer evaluation
├── bias_tracker.py                # Auto-balancing
├── mandatory_checks_integration.py # Data validation
├── parlay_builder.py              # EV-optimized builder
├── system_health_check.py         # Validation script
│
├── core_nlp.py                    # Intent parsing
├── core_style.py                  # Voice/tone
├── core_memory.py                 # Conversation memory
│
├── data/
│   ├── nfl_props.csv              # NFL props (927 rows)
│   ├── bankroll.json              # Bankroll tracking
│   └── override/
│       └── calibration_config.json # Confidence settings
│
├── deployment_results/            # Output directory
├── tests/                         # Test suite
└── docs/                          # Documentation
    ├── TRANSPARENCY_FIXES.md
    ├── OVERS_BIAS_FIX.md
    ├── THE_PHILOSOPHY.txt
    └── SYSTEM_COMPLETION_SUMMARY.md
```

## 🔧 Configuration

### Calibration Settings (`data/override/calibration_config.json`)
```json
{
  "version": "1.1",
  "global_multiplier": 0.98,
  "confidence_floor": 55,
  "confidence_cap": 95,
  "market_multipliers": {
    "Receptions": {"multiplier": 1.12, "variance": "low"},
    "Receiving Yards": {"multiplier": 1.08, "variance": "medium"}
  }
}
```

### System Constants
- `MIN_UNDERS_PER_PARLAY = 1` - Minimum UNDER picks per parlay
- `MAX_SAME_MARKET = 2` - Market diversity enforcement
- `BIAS_THRESHOLD = 0.60` - Bias detection threshold (60%)
- `Global multiplier = 0.98` - Confidence dampening (2%)

## 🎯 Philosophy: Conviction Betting

This system follows **conviction betting principles**:

1. **Tier-based confidence** - 80%+ picks get $5, 70%+ get $3, etc.
2. **Zero overlap** - Each pick appears in exactly ONE parlay (no hedging fear)
3. **Bias awareness** - 100% overs or 100% unders = red flag (auto-corrects)
4. **Quality over quantity** - 6 strategic parlays beats 15 random combinations

See `docs/THE_PHILOSOPHY.txt` for complete principles.

## 📊 Confidence Calibration Pipeline

8-layer system for accurate confidence values:

1. **Base**: 70% (normalized from source)
2. **Mandatory checks**: +pass_rate×10 (~+4%)
3. **Line favorability**: +1 to +5 based on difficulty
4. **Override engine**: -3 (YELLOW) or +3 (GREEN)
5. **Global multiplier**: ×0.98 (2% reduction)
6. **Market multiplier**: Varies (e.g., Receptions ×1.12)
7. **Variance penalty**: -5/-2/0 (high/medium/low)
8. **Additional adjustments**: Game script, situational

## 🧪 Testing

### Run Health Check
```bash
python3 system_health_check.py
```

**Checks**:
- Dependencies installed
- Data files present
- Core modules functional
- Main system operational
- Sports Dukes subsystem

### Run Test Suite
```bash
python3 -m pytest tests/ -v
```

**Expected**: 7/7 tests passing

### Manual Verification
```bash
# Generate parlays
python3 optimized_6_parlay_system.py

# Check output
head -20 deployment_results/real_names_betting_sheet.csv

# Verify zero overlap
python3 -c "
import pandas as pd
df = pd.read_csv('deployment_results/real_names_betting_sheet.csv')
keys = df['player'] + '|' + df['market']
print(f'Total: {len(keys)}, Unique: {len(keys.unique())}, Overlap: {len(keys) - len(keys.unique())}')
"
```

## 🔍 Troubleshooting

### System Not Generating Parlays
```bash
# Lower confidence threshold
# Edit optimized_6_parlay_system.py line ~1054
min_conf -= 5  # Already built-in for fallback

# Check data quality
python3 optimized_6_parlay_system.py 2>&1 | grep "Loaded.*plays"
# Should see: "✅ Loaded 927 plays from data/nfl_props.csv"
```

### All Confidence Values Same
**Status**: ✅ FIXED - Dynamic boosts added (67-73% range)

Verify fix:
```bash
python3 optimized_6_parlay_system.py 2>&1 | grep -o "[0-9]\{2\}\.[0-9]%" | sort -u
```

### Missing Data Files
```bash
# Check required files
ls -la data/nfl_props.csv
ls -la data/override/calibration_config.json
ls -la data/bankroll.json

# System creates sample MLB data if missing
# For NFL: Must provide nfl_props.csv
```

## 📈 Expected Performance

### Metrics (927 NFL Props)
- **Load time**: <1 second
- **Generation time**: 2-3 seconds
- **Output**: 5-6 parlays, 15-20 props
- **Confidence range**: 64.7% - 87.7%
- **Bias**: 54.9%/45.1% (auto-balanced)
- **Overlap**: 0 (guaranteed)

### Output Quality
- ✅ 1+ UNDER per parlay (enforced)
- ✅ 3-4 different markets per parlay
- ✅ Stakes weighted by confidence
- ✅ Full transparency on all adjustments

## 🛠️ Data Format

### Required CSV Columns
```csv
player,market,line,confidence,team,game_id,prediction
John Bates,receptions,1.5,74,WAS,NFL-20251013,OVER
```

### Optional Columns
- `projection` - Model projection value
- `edge` - Expected value edge
- `variance` - Prop variance level
- `stadium` - Game venue

### Supported Markets (NFL)
receptions, receiving yards, rush yards, pass yards, pass+rush yds, 
longest reception, fantasy score, kicking points, tackles+ast, sacks, 
field goals made, pass tds, rush+rec tds, etc.

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Setup
```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
python3 -m pytest tests/ -v

# Run linter
flake8 *.py
```

## 📝 Documentation

- **[TRANSPARENCY_FIXES.md](docs/TRANSPARENCY_FIXES.md)** - Bug fixes and solutions
- **[OVERS_BIAS_FIX.md](docs/OVERS_BIAS_FIX.md)** - UNDER enforcement details
- **[THE_PHILOSOPHY.txt](docs/THE_PHILOSOPHY.txt)** - Conviction betting principles
- **[SYSTEM_COMPLETION_SUMMARY.md](docs/SYSTEM_COMPLETION_SUMMARY.md)** - Full project summary
- **[copilot-instructions.md](.github/copilot-instructions.md)** - AI agent instructions

## 🗺️ Roadmap

### Completed ✅
- [x] Main 6-parlay system
- [x] Zero overlap enforcement
- [x] Bias detection and auto-balancing
- [x] Confidence transparency
- [x] PIX6 Anchor-Skill-Trigger strategy
- [x] Conversational CLI interface
- [x] Full test suite

### Planned 🚧
- [ ] Live data integration (Venice, PrizePicks APIs)
- [ ] Historical validation / backtesting
- [ ] Multi-sport support (MLB, NBA, NHL)
- [ ] Web dashboard
- [ ] Advanced Kelly sizing
- [ ] Performance analytics dashboard
- [ ] Docker containerization

## ⚖️ License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This software is for educational and research purposes only. Sports betting involves risk. Always bet responsibly and within your means. The authors are not responsible for any financial losses incurred through use of this system.

## 🙏 Acknowledgments

- Built with conviction betting principles
- Inspired by professional sports betting research
- Thanks to the open-source community

## 📧 Contact

Project Link: [https://github.com/yourusername/6-parlay-lock](https://github.com/yourusername/6-parlay-lock)

---

**Made with 🎯 by conviction bettors, for conviction bettors**

*"Bet your BEST picks with CONVICTION, not all picks with hope."*

### 5. NFL Props Pressure Testing (NEW! ⚡)
```bash
# Interactive menu-driven testing
./run_pressure_test.sh

# Options:
# 1. Quick Test (30s - verify setup)
# 2. Normal Load (10 RPS for 60s)
# 3. Game Day Load (50 RPS for 180s)
# 4. Full Test Suite (all scenarios)
# 5. Find Breaking Point

# Or run directly:
python3 nfl_props_pressure_tester.py

# Test individual components:
python3 nfl_props_load_generator.py  # Test load generation
python3 pressure_test_monitor.py     # Test monitoring

# Custom configuration:
python3 nfl_props_pressure_tester.py --config my_config.json
```

**What it does**: Comprehensive load and performance testing framework
- **Load Generation**: Realistic NFL prop requests (Mahomes, Jefferson, McCaffrey)
- **Test Scenarios**: Warmup, Normal, Game Day, Sunday Surge, Super Bowl, Breaking Point, Recovery
- **Performance Monitoring**: RPS, latency (P50/P95/P99), error rate, CPU, memory
- **Bottleneck Detection**: Identifies CPU, memory, latency, error rate issues
- **Recommendations**: Actionable optimization suggestions

**Output**: 
- Live stats: `📊 RPS: 150 | Latency: 234ms (p50) 891ms (p99) | Errors: 2.1% | CPU: 45.3%`
- JSON report: `pressure_test_report_YYYYMMDD_HHMMSS.json`

**See**: `NFL_PROPS_PRESSURE_TESTING.md` for full documentation

# -6-parlay-lock
