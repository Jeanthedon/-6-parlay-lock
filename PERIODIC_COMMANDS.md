# ⏰ Periodic Maintenance Commands

## 📅 Daily Commands (Before Generating Parlays)

### 1. System Health Check (30 seconds)
```bash
python3 system_health_check.py
```
**What it does:**
- Verifies dependencies installed
- Checks data files exist
- Tests core modules
- Validates main system
- Confirms Sports Dukes working

**When to run:** Every day before generating parlays

---

### 2. Generate Today's Parlays (2-3 minutes)
```bash
# NFL (default)
python3 optimized_6_parlay_system.py

# MLB
python3 optimized_6_parlay_system.py --league MLB
```
**Output:**
- `deployment_results/real_names_betting_sheet.csv`
- `deployment_results/parlay_locks_TIMESTAMP.json`
- `deployment_results/summary_report_TIMESTAMP.txt`

**When to run:** Daily when new props available

---

### 3. Conversational Interface (as needed)
```bash
python3 talk_to_system.py
```
**Commands:**
- `what's hittin` - Generate 6 parlays
- `bankroll` - Check current bankroll
- `log win LOCK1` - Record win
- `log loss LOCK2` - Record loss

**When to run:** Daily for quick access

---

## 🏈 Game Day Commands (NFL Sundays, MLB Games)

### 1. Quick Parlay Generation
```bash
# Interactive menu
./run_pressure_test.sh

# Or direct
python3 parlay_builder.py
```

### 2. Check Bias Before Placing Bets
```bash
# Check if your picks are balanced
python3 -c "
from optimized_6_parlay_system import OptimizedSixParlaySystem
system = OptimizedSixParlaySystem()
plays = system.load_data('data/nfl_props.csv', 'NFL')
# Bias check happens automatically
"
```

---

## 📊 Weekly Commands (Every Sunday Night / Monday)

### 1. Log Results (After games finish)
```bash
python3 talk_to_system.py
# Then use: log win LOCK1, log loss LOCK2, etc.
```

### 2. Generate Performance Report
```bash
python3 -c "
from optimized_6_parlay_system import OptimizedSixParlaySystem
system = OptimizedSixParlaySystem(use_advanced_analytics=True)
report = system.performance_analyzer.generate_performance_report()
print(report)
"
```

### 3. Update Data Files
```bash
# Backup old data
cp data/nfl_props.csv data/backups/nfl_props_$(date +%Y%m%d).csv

# Download new props (manual or script)
# Update data/nfl_props.csv with new week's props
```

---

## 🧪 Testing Commands (Weekly or After Changes)

### 1. Full System Pressure Test (30-40 minutes)
```bash
python3 nfl_props_pressure_tester.py
```
**When to run:**
- Weekly to establish baseline
- After code changes
- Before major betting events

### 2. Quick Validation Test (30 seconds)
```bash
./run_pressure_test.sh
# Select: 1 (Quick Test)
```

### 3. Smart Prop Validation
```bash
python3 system_pressure_tester.py
```
**When to run:**
- After updating override rules
- Weekly validation

---

## 🔄 Monthly Commands (End of Month)

### 1. Review Bankroll History
```bash
cat data/bankroll.json
cat data/parlay_learning_history.json
```

### 2. Archive Old Results
```bash
# Create monthly archive
mkdir -p archives/$(date +%Y-%m)
mv deployment_results/*.json archives/$(date +%Y-%m)/
mv deployment_results/*.txt archives/$(date +%Y-%m)/
# Keep CSVs for reference
```

### 3. Clean Temporary Files
```bash
# Remove old pressure test files
rm -f data/pressure_test_batch_*.csv
rm -f pressure_test_report_*.json
rm -f quick_test_config.json
rm -f game_day_config.json
```

### 4. Update Dependencies
```bash
pip install --upgrade pandas numpy python-dotenv psutil
```

---

## 🔧 Git/GitHub Commands (As Needed)

### 1. Commit Changes (After Updates)
```bash
git add .
git commit -m "Update: [describe changes]"
git push origin main
```

### 2. Pull Latest (If collaborating)
```bash
git pull origin main
```

### 3. Create Backup Branch
```bash
git checkout -b backup-$(date +%Y%m%d)
git push origin backup-$(date +%Y%m%d)
git checkout main
```

---

## ⚡ Automation Setup (Optional)

### Create Daily Runner Script
```bash
cat > daily_parlay_run.sh << 'EOF'
#!/bin/bash
# Daily Parlay Generation Script

echo "🏈 Running daily parlay generation..."
echo "Date: $(date)"

# Health check
python3 system_health_check.py

# Generate parlays
python3 optimized_6_parlay_system.py

# Show summary
echo "✅ Parlays generated! Check deployment_results/"
ls -lh deployment_results/ | tail -5
EOF

chmod +x daily_parlay_run.sh
```

### Use with Cron (macOS/Linux)
```bash
# Edit crontab
crontab -e

# Add daily run at 9 AM
0 9 * * * cd "/Volumes/Million Plug/6 parlay lock " && ./daily_parlay_run.sh >> logs/daily_run.log 2>&1

# Add weekly cleanup on Mondays at midnight
0 0 * * 1 cd "/Volumes/Million Plug/6 parlay lock " && rm -f data/pressure_test_batch_*.csv
```

### Use with launchd (macOS preferred)
```bash
cat > ~/Library/LaunchAgents/com.parlaylock.daily.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.parlaylock.daily</string>
    <key>ProgramArguments</key>
    <array>
        <string>/Volumes/Million Plug/6 parlay lock /daily_parlay_run.sh</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>9</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>/tmp/parlaylock_daily.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/parlaylock_daily_error.log</string>
</dict>
</plist>
EOF

# Load the job
launchctl load ~/Library/LaunchAgents/com.parlaylock.daily.plist
```

---

## 📋 Quick Reference Cheat Sheet

| Frequency | Command | Time | Purpose |
|-----------|---------|------|---------|
| **Daily** | `python3 system_health_check.py` | 30s | Verify system working |
| **Daily** | `python3 optimized_6_parlay_system.py` | 2-3m | Generate parlays |
| **Daily** | `python3 talk_to_system.py` | - | Interactive interface |
| **Game Day** | `python3 parlay_builder.py` | 1m | Build EV parlays |
| **Weekly** | Log results via talk_to_system | 5m | Track performance |
| **Weekly** | `python3 nfl_props_pressure_tester.py` | 30-40m | Performance test |
| **Monthly** | Archive old results | 2m | Clean up files |
| **Monthly** | Update dependencies | 1m | Keep packages current |
| **As Needed** | `git commit && git push` | 30s | Save changes |

---

## 🎯 Recommended Daily Workflow

### Morning (9 AM)
```bash
# 1. Health check
python3 system_health_check.py

# 2. Generate parlays
python3 optimized_6_parlay_system.py

# 3. Review output
cat deployment_results/summary_report_*.txt | tail -50
```

### Before Games (30 min before kickoff)
```bash
# Review parlays
cat deployment_results/real_names_betting_sheet.csv

# Optional: Build custom parlays
python3 talk_to_system.py
# Type: "build nfl parlays"
```

### After Games (Night)
```bash
# Log results
python3 talk_to_system.py
# Type: "log win LOCK1", "log loss LOCK2", etc.

# Check bankroll
# Type: "bankroll"
```

---

## 💡 Pro Tips

### Create Aliases (Add to ~/.zshrc)
```bash
# Add these to your shell config
alias parlays='cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py'
alias health='cd "/Volumes/Million Plug/6 parlay lock " && python3 system_health_check.py'
alias talk='cd "/Volumes/Million Plug/6 parlay lock " && python3 talk_to_system.py'
alias results='cat "/Volumes/Million Plug/6 parlay lock /deployment_results/summary_report_"*.txt | tail -50'

# Then reload shell
source ~/.zshrc
```

### Monitor System (Keep Terminal Open)
```bash
# Watch for new parlays
watch -n 300 'ls -lh deployment_results/ | tail -5'

# Monitor logs
tail -f logs/daily_run.log
```

### Backup Important Files
```bash
# Weekly backup
tar -czf backups/parlay_backup_$(date +%Y%m%d).tar.gz \
  data/ \
  deployment_results/ \
  *.py \
  README.md \
  STATUS.txt
```

---

## 🚨 Emergency Commands

### If System Breaks
```bash
# Reset to clean state
git stash
git pull origin main
pip install -r requirements.txt
python3 system_health_check.py
```

### If Data Corrupted
```bash
# Restore from backup
cp data/backups/nfl_props_YYYYMMDD.csv data/nfl_props.csv
```

### If Bankroll File Issues
```bash
# Reset bankroll (creates new file)
rm data/bankroll.json
python3 talk_to_system.py
# Type: "bankroll"
```

---

## 📞 Support Commands

### Check System Version
```bash
git log --oneline -1
```

### Generate Debug Report
```bash
cat > debug_report.txt << EOF
System: $(uname -a)
Python: $(python3 --version)
Date: $(date)
Files: $(ls -la data/)
Last Run: $(ls -lh deployment_results/ | tail -3)
EOF
cat debug_report.txt
```

### Test All Components
```bash
python3 system_health_check.py && \
python3 nfl_props_load_generator.py && \
python3 pressure_test_monitor.py && \
echo "✅ All components working!"
```

---

**Last Updated:** October 15, 2025
**Status:** Production Ready
**Automation Level:** Configurable (manual → cron → launchd)
