# 🏈 NFL Prop Betting Cron Schedule

## Quick Copy-Paste Setup

Open crontab and paste this:

```bash
crontab -e
```

Then add these lines:

```bash
# ═══════════════════════════════════════════════════════════════
#  NFL PROP BETTING AUTOMATION
# ═══════════════════════════════════════════════════════════════

# TUESDAY 2 PM - Props first drop (opening lines)
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1

# THURSDAY 10-4 PM - Track sharp money (every 10 min)
*/10 10-16 * * 4 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1

# FRIDAY 9-8 PM - Injury reports + public money (every 30 min)
*/30 9-20 * * 5 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1

# SATURDAY 9-6 PM - Final adjustments (every 30 min)
*/30 9-18 * * 6 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1

# SUNDAY 9-12 PM - Last sharp action before kickoff (every 15 min)
*/15 9-12 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1
```

Save and exit (`:wq` in vim, or Ctrl+X in nano)

---

## 📅 NFL Week Timeline

### **Tuesday 2 PM** - Props Drop
**What happens:** Sportsbooks post next week's props  
**Why bet now:** Opening lines before sharp money moves them  
**Your edge:** Best value before the market adjusts  

**Cron:**
```bash
0 14 * * 2
```

**Manual command:**
```bash
cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py
```

---

### **Thursday 10 AM - 4 PM** - 1st Line Movement (Sharp Money)
**What happens:** Professional bettors place their bets  
**Why monitor:** See where the smart money is going  
**Frequency:** Every 10 minutes (37 runs)

**Cron:**
```bash
*/10 10-16 * * 4
```

**What you're watching:**
- Line movements of 0.5+ (significant)
- Props getting hammered (sharp action)
- Lines moving against public perception

---

### **Friday 9 AM - 8 PM** - Injury Reports + Public Money
**What happens:** Injury reports drop at 4 PM ET  
**Why monitor:** React to news before lines adjust  
**Frequency:** Every 30 minutes (24 runs)

**Cron:**
```bash
*/30 9-20 * * 5
```

**Key times:**
- **4:00 PM ET** - Official injury report
- **4:30 PM ET** - Lines adjust
- **5:00 PM ET** - Public betting starts

---

### **Saturday 9 AM - 6 PM** - Final Adjustments
**What happens:** Last-minute news, weather updates  
**Why monitor:** Catch any late-breaking value  
**Frequency:** Every 30 minutes (20 runs)

**Cron:**
```bash
*/30 9-18 * * 6
```

**Watch for:**
- Weather changes (wind, rain, snow)
- Late scratches or activations
- Spread/total movements affecting props

---

### **Sunday 9 AM - 12 PM** - Final Sharp Action
**What happens:** Last sharp money before 1 PM ET kickoffs  
**Why monitor:** Final edge before games start  
**Frequency:** Every 15 minutes (13 runs)

**Cron:**
```bash
*/15 9-12 * * 0
```

**Critical window:**
- **9:00 AM** - Early sharp action
- **11:00 AM** - Late lineup confirmations
- **12:00 PM** - Last chance before kickoff

---

## 🎯 Recommended Strategy

### **Conservative Approach** (2 runs/week)
Best for: Beginners, small bankrolls, manual review

```bash
# Tuesday 2 PM - Props drop
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1

# Sunday 10 AM - Final check
0 10 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1
```

**Total runs:** 2/week  
**Time commitment:** 10 minutes review each time

---

### **Moderate Approach** (40 runs/week)
Best for: Intermediate, moderate bankrolls, some automation

```bash
# Tuesday 2 PM
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1

# Thursday every 10 min (10-4)
*/10 10-16 * * 4 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1

# Sunday every 15 min (9-12)
*/15 9-12 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1
```

**Total runs:** 40/week  
**Time commitment:** 15 minutes monitoring Thursday, 20 minutes Sunday

---

### **Aggressive Approach** (95 runs/week) ⚡
Best for: Advanced, large bankrolls, full automation

Use the complete 5-line setup at the top of this file.

**Total runs:** 95/week  
**Time commitment:** Check logs 2x daily, intervene only on alerts

---

## 📊 Expected Run Frequency

| Day | Runs | Total |
|-----|------|-------|
| Monday | 0 | - |
| **Tuesday** | 1 | 1 |
| Wednesday | 0 | 1 |
| **Thursday** | 37 | 38 |
| **Friday** | 24 | 62 |
| **Saturday** | 20 | 82 |
| **Sunday** | 13 | **95** |

**Peak activity:** Friday-Sunday (57 runs, 60% of total)

---

## 🔧 Installation & Testing

### 1. Test Manual Run First
```bash
cd "/Volumes/Million Plug/6 parlay lock "
python3 optimized_6_parlay_system.py
```

**Expected:** 
- 5-6 parlays generated
- CSV file in deployment_results/
- No errors

---

### 2. Add to Crontab
```bash
crontab -e
```

Paste one of the strategies above, then save.

---

### 3. Verify Cron is Active
```bash
crontab -l
```

**Should see:** Your cron entries listed

---

### 4. Monitor Logs
```bash
# Watch live
tail -f /tmp/nfl_parlay.log

# View last 50 lines
tail -50 /tmp/nfl_parlay.log

# Search for errors
grep -i error /tmp/nfl_parlay.log
```

---

## ⚠️ Important Notes

### Timezone Considerations
All times assume **Eastern Time (ET)** since:
- NFL injury reports: 4 PM ET Friday
- Most sportsbooks: Eastern time
- Game times: 1 PM ET, 4:05 PM ET, 8:20 PM ET (Sunday)

**If you're in a different timezone:**
- Pacific (PT): Subtract 3 hours
- Central (CT): Subtract 1 hour  
- Mountain (MT): Subtract 2 hours

Example for Pacific Time:
```bash
# Tuesday 11 AM PT (instead of 2 PM ET)
0 11 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay.log 2>&1
```

---

### Sportsbook-Specific Timing

**DraftKings/FanDuel:**
- Props drop: Tuesday 1-3 PM ET
- Best time: 2 PM ET ✅

**BetMGM/Caesars:**
- Props drop: Tuesday 3-5 PM ET
- Adjust to: 4 PM ET (`0 16 * * 2`)

**Offshore (Bovada/BetOnline):**
- Props drop: Monday night or Tuesday morning
- Adjust to: Tuesday 10 AM ET (`0 10 * * 2`)

---

### System Load & Rate Limiting

**Light load:** 2 runs/week (Conservative)  
**Moderate load:** 40 runs/week (Moderate)  
**Heavy load:** 95 runs/week (Aggressive)

**If you see rate limiting:**
1. Reduce frequency (every 15 min → every 30 min)
2. Skip off-peak times (Tuesday/Wednesday)
3. Focus on Sunday morning only

---

## 🎯 THE BEST Integration

Add conviction enforcement to your cron jobs:

```bash
# Tuesday 2 PM with THE BEST enforcement
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py && python3 the_best.py >> /tmp/nfl_parlay.log 2>&1
```

This will:
1. Generate parlays
2. Enforce conviction betting (block <70%)
3. Apply 80/20 staking (3x for 85%+)
4. Log everything

---

## 📱 Alert Integration (Optional)

### Email Alerts on Elite Plays
Add this to your cron:

```bash
# Sunday morning with email alert
*/15 9-12 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py && python3 the_best.py && (grep "ELITE" /tmp/nfl_parlay.log | tail -1 | mail -s "Elite NFL Play Alert" your@email.com) >> /tmp/nfl_parlay.log 2>&1
```

---

## 🧪 Testing Cron Without Waiting

Test a cron job immediately:

```bash
# Simulate Tuesday 2 PM run
cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/nfl_parlay_test.log 2>&1

# Check output
cat /tmp/nfl_parlay_test.log
```

---

## 🛑 Disable/Pause Automation

### Temporarily Disable
```bash
crontab -e
# Add # to comment out lines
# 0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " ...
```

### Completely Remove
```bash
crontab -r  # WARNING: Removes ALL cron jobs
```

### Better: Disable for 1 week
```bash
crontab -e
# Add date condition
0 14 * * 2 [ $(date +\%U) -ne 42 ] && cd "/Volumes/Million Plug/6 parlay lock " ...
# This skips week 42 only
```

---

## 📈 Performance Tracking

### Daily Summary
```bash
# Count parlays generated today
grep "LOCK" /tmp/nfl_parlay.log | grep $(date +%Y-%m-%d) | wc -l

# Show conviction distribution
grep "ELITE\|STRONG\|STANDARD" /tmp/nfl_parlay.log | tail -20
```

### Weekly Summary
```bash
# Total runs this week
grep $(date +%Y-%m-%d) /tmp/nfl_parlay.log | wc -l

# Errors this week
grep -i "error\|failed" /tmp/nfl_parlay.log | grep $(date +%Y-%m)
```

---

## 🚀 Quick Commands Reference

```bash
# View cron schedule
crontab -l

# Edit cron schedule
crontab -e

# Watch logs live
tail -f /tmp/nfl_parlay.log

# Check system health
python3 system_health_check.py

# Generate parlays manually
python3 optimized_6_parlay_system.py

# Enforce conviction
python3 the_best.py

# Weekly evolution
python3 weekly_evolution_cycle.py
```

---

## 🏆 THE BEST NFL Weekly Workflow

### Monday Morning
```bash
python3 weekly_evolution_cycle.py  # Analyze weekend
```

### Tuesday 2 PM
```
(Automated) Props drop, system generates initial picks
```

### Thursday 10-4 PM
```
(Automated) Monitor sharp money every 10 min
```

### Friday Morning
```bash
python3 optimized_6_parlay_system.py
python3 the_best.py
# Review betting sheet before placing bets
```

### Friday-Sunday
```
(Automated) Monitor line movements and injury news
```

### Sunday Before 1 PM
```
Final review of parlays, place bets, enjoy the games!
```

---

**Your NFL automation is ready. Set it and forget it (mostly). 🏈🚀**
