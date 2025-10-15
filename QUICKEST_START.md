# 🚀 QUICKEST START - Get Running in 30 Seconds

## Step 1: Health Check
```bash
python3 system_health_check.py
```

**Expected Output:**
```
🎉 ALL CHECKS PASSED - System ready to use!

Quick Start Commands:
  python3 optimized_6_parlay_system.py  # Generate 6 parlays
  python3 talk_to_system.py             # Conversational CLI
  python3 parlay_builder.py             # Test parlay builder
```

---

## Step 2: Generate Your First Parlays
```bash
python3 optimized_6_parlay_system.py
```

**Expected Output:**
- 5-6 parlays generated (LOCK 1 often fails due to high 80% threshold)
- $15-20 total investment
- Zero player overlap
- Balanced predictions (~55% over / ~45% under)
- Market variety: 3-4 different markets per parlay

**Files Created:**
- `deployment_results/real_names_betting_sheet.csv`
- `deployment_results/parlay_locks_TIMESTAMP.json`
- `deployment_results/summary_report_TIMESTAMP.txt`

---

## Step 3 (Optional): Use Conversational Interface
```bash
python3 talk_to_system.py
```

**Commands:**
- `"what's hittin"` → Generate parlays for default league
- `"what's hittin today NFL"` → Generate NFL parlays
- `"bankroll"` → Check current status
- `"build nfl parlays"` → Advanced 3-5 leg builder
- `"quit"` → Exit

---

## Common Issues (Already Fixed!)

✅ **Market Diversity** - System auto-mixes markets (max 2 per type)
✅ **Confidence Variation** - Dynamic boosts (67-73% range)
✅ **Bias Detection** - Auto-balances to 55%/45% over/under
✅ **Duplicate Players** - Unique key prevents same player twice

---

## If Something Breaks

### Missing Dependencies?
```bash
pip install pandas numpy python-dotenv fastapi uvicorn pydantic
```

### Missing Data Files?
```bash
ls -la data/nfl_props.csv                    # Should show 927 props
ls -la data/override/calibration_config.json
ls -la data/bankroll.json
```

### System Not Generating Parlays?
```bash
# Check what's loaded
python3 optimized_6_parlay_system.py 2>&1 | head -20

# Should see:
# ✅ Loaded 927 plays from data/nfl_props.csv
```

### Need More Help?
```bash
# Read full AI instructions
cat .github/copilot-instructions.md

# Check troubleshooting guide (10 common issues)
grep -A 10 "Troubleshooting Guide" .github/copilot-instructions.md
```

---

## That's It!

You're now running a professional 6-parlay betting system with:
- Confidence-based tier assignment
- Market diversity enforcement  
- Bias auto-balancing
- Override engine evaluation
- Zero overlap guarantee

**Next:** Customize confidence boosts, adjust market diversity, or integrate live data providers.
