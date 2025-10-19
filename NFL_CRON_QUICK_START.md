# 🏈 NFL CRON - READY TO PASTE

## For YOUR System (using enhanced_nfl_betting_system.py)

```bash
# Open crontab
crontab -e

# Then paste one of these setups:
```

---

## 🎯 CONSERVATIVE (Recommended to Start) - 2 runs/week

```bash
# Tuesday 2 PM - Props drop
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1

# Sunday 10 AM - Final check before games
0 10 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1
```

**Time:** 10 minutes/week
**Best for:** Manual review, beginners

---

## 🔥 MODERATE (With Sharp Money Tracking) - 40 runs/week

```bash
# Tuesday 2 PM - Props drop
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1

# Thursday every 10 min (10 AM - 4 PM) - Sharp money
*/10 10-16 * * 4 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1

# Sunday every 15 min (9 AM - 12 PM) - Final edge
*/15 9-12 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1
```

**Time:** 35 minutes monitoring/week
**Best for:** Tracking sharp money, intermediate

---

## ⚡ AGGRESSIVE (Full Automation) - 95 runs/week

```bash
# TUESDAY 2 PM - Props drop
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1

# THURSDAY 10-4 PM - Sharp money (every 10 min)
*/10 10-16 * * 4 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1

# FRIDAY 9-8 PM - Injury reports (every 30 min)
*/30 9-20 * * 5 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1

# SATURDAY 9-6 PM - Final adjustments (every 30 min)
*/30 9-18 * * 6 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1

# SUNDAY 9-12 PM - Last sharp action (every 15 min)
*/15 9-12 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1
```

**Time:** 2 check-ins/day
**Best for:** Advanced, large bankroll, full automation

---

## 🏆 WITH THE BEST CONVICTION ENFORCEMENT

Add `&& python3 the_best.py` to any line:

```bash
# Example: Tuesday with conviction enforcement
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py && python3 the_best.py >> /tmp/nfl_parlay.log 2>&1
```

This will:
- Generate parlays
- Block all <70% plays
- Apply 3x stake to 85%+ plays (ELITE)
- Apply 2x stake to 80%+ plays (STRONG)
- Log everything

---

## 📊 Quick Commands

```bash
# View your current cron jobs
crontab -l

# Edit cron jobs
crontab -e

# Watch logs live
tail -f /tmp/nfl_parlay.log

# View last 50 log lines
tail -50 /tmp/nfl_parlay.log

# Count how many times system ran today
grep $(date +%Y-%m-%d) /tmp/nfl_parlay.log | wc -l

# Test manual run right now
cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py
```

---

## ⏰ Timezone Adjustments

**All times are Eastern Time (ET)**

### If you're in Pacific Time (PT):
Subtract 3 hours:
```bash
# Tuesday 11 AM PT (instead of 2 PM ET)
0 11 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1
```

### If you're in Central Time (CT):
Subtract 1 hour:
```bash
# Tuesday 1 PM CT (instead of 2 PM ET)
0 13 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 enhanced_nfl_betting_system.py >> /tmp/nfl_parlay.log 2>&1
```

---

## 🧪 Test Before Automating

1. **Test the script manually:**
```bash
python3 enhanced_nfl_betting_system.py
```

2. **If it works, add to crontab:**
```bash
crontab -e
```

3. **Paste one of the setups above**

4. **Save and exit** (`:wq` in vim, Ctrl+X in nano)

5. **Verify it's active:**
```bash
crontab -l
```

---

## 📅 Weekly Workflow

**Monday Morning:**
```bash
python3 weekly_evolution_cycle.py
```
Analyzes weekend results, suggests improvements

**Tuesday 2 PM:**
```
(Automated) Props drop, system generates
```

**Thursday-Saturday:**
```
(Automated) Monitors sharp money & injuries
```

**Sunday Before 1 PM:**
```
Review betting sheet → Place bets → Enjoy games!
```

---

## 🛑 Pause/Disable Automation

### Temporarily pause:
```bash
crontab -e
# Add # to comment out a line
# 0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " ...
```

### Remove all cron jobs:
```bash
crontab -r  # WARNING: Removes EVERYTHING
```

---

**Your NFL system is ready to automate! 🏈🚀**

**Recommendation:** Start with CONSERVATIVE (2 runs/week) for the first month, then upgrade to MODERATE once you're comfortable.
