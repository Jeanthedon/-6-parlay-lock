# Cron Expressions for Prop Betting Schedule

## 📅 When Props First Drop

### NFL Props Release Times
```bash
# Tuesday afternoon (next week's games posted)
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_tuesday.log 2>&1

# Wednesday morning (full slate available)
0 9 * * 3 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_wednesday.log 2>&1
```

### MLB Props Release Times
```bash
# Daily at 10 AM (when lineups posted)
0 10 * * * cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_mlb_morning.log 2>&1

# Daily at 3 PM (lineups confirmed)
0 15 * * * cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_mlb_afternoon.log 2>&1
```

---

## 📊 1st Line Change Detection (Early Sharp Money)

### Monitor Every 15 Minutes (Tuesday-Friday)
```bash
# Check for line movements every 15 min (Tue-Fri, 9 AM - 5 PM)
*/15 9-17 * * 2-5 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_1st_movement.log 2>&1
```

### Aggressive Monitoring (Every 10 Minutes)
```bash
# Every 10 min for first line changes (Tue-Thu, 10 AM - 4 PM)
*/10 10-16 * * 2-4 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_1st_movement.log 2>&1
```

---

## 📈 2nd Line Change Detection (Public Money + Injury News)

### Friday-Saturday Monitoring
```bash
# Every 30 minutes Friday (injury reports drop at 4 PM)
*/30 9-20 * * 5 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_2nd_movement_fri.log 2>&1

# Every 30 minutes Saturday (final adjustments)
*/30 9-18 * * 6 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_2nd_movement_sat.log 2>&1
```

### Sunday Pre-Game (Final Sharp Action)
```bash
# Every 15 minutes Sunday morning (9 AM - 12 PM)
*/15 9-12 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_sunday_final.log 2>&1
```

---

## 🎯 Complete NFL Weekly Schedule

### Recommended Full Automation
```bash
# TUESDAY: Props drop - initial run
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_tue.log 2>&1

# WEDNESDAY: Full slate - morning check
0 9 * * 3 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_wed.log 2>&1

# THURSDAY: Sharp money tracking (every 10 min, 10 AM - 4 PM)
*/10 10-16 * * 4 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_thu.log 2>&1

# FRIDAY: Injury news + public money (every 30 min, 9 AM - 8 PM)
*/30 9-20 * * 5 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_fri.log 2>&1

# SATURDAY: Final adjustments (every 30 min, 9 AM - 6 PM)
*/30 9-18 * * 6 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_sat.log 2>&1

# SUNDAY: Pre-game final (every 15 min, 9 AM - 12 PM)
*/15 9-12 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_sun.log 2>&1
```

---

## 🏀 NBA Props Schedule (October - June)

```bash
# Daily at 11 AM (lineups posted)
0 11 * 10-6 * cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_nba_morning.log 2>&1

# Daily at 5 PM (lineups locked)
0 17 * 10-6 * cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_nba_evening.log 2>&1
```

---

## ⚾ MLB Props Schedule (April - October)

```bash
# Daily at 10 AM (starting lineups posted)
0 10 * 4-10 * cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_mlb_10am.log 2>&1

# Daily at 3 PM (lineups confirmed, weather checked)
0 15 * 4-10 * cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_mlb_3pm.log 2>&1

# Daily at 6 PM (late scratches)
0 18 * 4-10 * cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay_mlb_6pm.log 2>&1
```

---

## 🎓 Cron Format Reference

```
* * * * * command
│ │ │ │ │
│ │ │ │ └─── Day of week (0-7, Sunday=0 or 7)
│ │ │ └───── Month (1-12)
│ │ └─────── Day of month (1-31)
│ └───────── Hour (0-23)
└─────────── Minute (0-59)
```

### Common Patterns
| Pattern | Meaning |
|---------|---------|
| `*/5` | Every 5 (minutes/hours) |
| `0 9 * * *` | Daily at 9 AM |
| `0 9 * * 1-5` | Weekdays at 9 AM |
| `0 9 * * 0` | Sundays at 9 AM |
| `*/15 9-17 * * 2-5` | Every 15 min, 9-5, Tue-Fri |
| `0 14 * * 2` | Tuesdays at 2 PM |

### Day of Week Reference
- `0` or `7` = Sunday
- `1` = Monday
- `2` = Tuesday
- `3` = Wednesday
- `4` = Thursday
- `5` = Friday
- `6` = Saturday

---

## 💡 Smart Strategy

### Phase 1: Props Drop (Best Lines)
**Tuesday 2 PM** - Grab opening lines before sharp money moves them
```bash
0 14 * * 2
```

### Phase 2: 1st Movement (Sharp Money)
**Wednesday-Thursday** - Track where professionals are betting
```bash
*/10 10-16 * * 2-4  # Every 10 min, Wed-Thu
```

### Phase 3: 2nd Movement (Injury News + Public)
**Friday-Saturday** - React to injury reports and public betting
```bash
*/30 9-20 * * 5     # Every 30 min Friday
*/30 9-18 * * 6     # Every 30 min Saturday
```

### Phase 4: Final Sharp Action
**Sunday Morning** - Last-minute sharp money before kickoff
```bash
*/15 9-12 * * 0     # Every 15 min Sunday morning
```

---

## 🚀 Quick Setup

### Add to crontab:
```bash
crontab -e
```

### Paste this minimal setup:
```bash
# Props drop Tuesday 2 PM
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay.log 2>&1

# 1st line movement Thu (every 10 min, 10-4)
*/10 10-16 * * 4 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay.log 2>&1

# 2nd line movement Fri-Sat (every 30 min)
*/30 9-20 * * 5-6 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay.log 2>&1

# Final Sunday (every 15 min, 9-12)
*/15 9-12 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 optimized_6_parlay_system.py >> /tmp/parlay.log 2>&1
```

### View logs:
```bash
tail -f /tmp/parlay.log
```

---

## 📊 Expected Run Frequency

**Light Week (Tue-Wed only)**: 2 runs
**Moderate Week (+ Thu)**: 38 runs
**Heavy Week (+ Fri-Sun)**: 100+ runs
**Full automation**: ~150 runs/week during NFL season

---

## ⚠️ Important Notes

1. **Adjust for your sportsbook** - Props may drop at different times
2. **Consider rate limits** - Don't hammer the system too frequently
3. **Check logs regularly** - Monitor `/tmp/parlay.log` for errors
4. **Disable when not needed** - Comment out lines with `#` in crontab

---

**Best Practice**: Start with Tuesday drop + Sunday final only, then add mid-week monitoring as needed.
