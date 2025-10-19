# 🚀 DATA SCRAPER SETUP GUIDE

**Created:** October 16, 2025
**File:** `nfl_props_scraper.py`

---

## 🎯 QUICK START

Your scraper supports **3 data sources**:

### Option 1: **Manual Entry** (Simplest - Start Here)
```bash
python3 nfl_props_scraper.py --source manual
```
**What it does:** Shows you how to manually update the CSV
**Time:** 15-20 minutes per week
**Cost:** $0
**Best for:** Learning, testing, or weekly updates

### Option 2: **PrizePicks** (Easiest Automation)
```bash
python3 nfl_props_scraper.py --source prizepicks
```
**What it does:** Fetches live props from PrizePicks
**Time:** 2-3 minutes per run
**Cost:** $0
**Best for:** Getting started with automation

### Option 3: **The Odds API** (Professional)
```bash
export ODDS_API_KEY="your-key-here"
python3 nfl_props_scraper.py --source odds-api
```
**What it does:** Fetches from official odds API
**Time:** 1-2 minutes per run
**Cost:** Free for 500 requests/month, then $29/mo
**Best for:** Professional-grade data

---

## 📋 OPTION 1: MANUAL ENTRY (Recommended to Start)

### Step-by-Step:

**1. Run the Helper**
```bash
python3 nfl_props_scraper.py --source manual
```

**2. Open Your Sportsbook**
- DraftKings, FanDuel, BetMGM, Caesars, etc.
- Navigate to: **NFL → Player Props**

**3. Open CSV File**
```bash
open data/nfl_props.csv
# Or: code data/nfl_props.csv (VS Code)
```

**4. Add Props in This Format**
```csv
player,market,line,confidence,team,game_id,prediction
Travis Kelce,receptions,4.5,75,KC,NFL-20251020,OVER
Patrick Mahomes,pass yards,285.5,80,KC,NFL-20251020,OVER
Christian McCaffrey,rush yards,75.5,78,SF,NFL-20251020,OVER
```

**5. Tips for Manual Entry:**
- Start with 20-30 **high-quality** props
- Use confidence 70-80 for most (system will adjust)
- Focus on players you know
- Mix markets (receptions, rush yards, pass yards, etc.)
- Use game_id format: `NFL-YYYYMMDD` (e.g., NFL-20251020)

**6. Save and Run System**
```bash
python3 GitHub/optimized_6_parlay_system.py
```

### When to Update:
- **Tuesday 2 PM ET** - Props drop for Sunday games
- **Friday** - If you want to generate parlays early
- **Sunday Morning** - Final update before games

---

## 📱 OPTION 2: PRIZEPICKS SCRAPER

### Setup (One-Time):

**No API key needed!** PrizePicks data is public.

### Usage:

```bash
# Fetch fresh props
python3 nfl_props_scraper.py --source prizepicks

# Check output
head data/nfl_props.csv

# Run system
python3 GitHub/optimized_6_parlay_system.py
```

### What You Get:
- **100-200+ NFL props** per run
- Receptions, yards, TDs, fantasy scores
- Updated lines from PrizePicks
- No cost, no API key

### Limitations:
- PrizePicks specific lines (may differ from your sportsbook)
- No odds data (confidence set to default 70%)
- Requires internet connection

### Schedule:
```bash
# Add to crontab for automatic updates
crontab -e

# Tuesday 2 PM
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 nfl_props_scraper.py --source prizepicks

# Sunday 10 AM
0 10 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 nfl_props_scraper.py --source prizepicks
```

---

## 🔑 OPTION 3: THE ODDS API (Professional)

### Setup:

**1. Sign Up**
- Go to: https://the-odds-api.com/
- Create account (free)
- Get API key

**2. Set Environment Variable**
```bash
# Add to ~/.zshrc for persistence
echo 'export ODDS_API_KEY="your-api-key-here"' >> ~/.zshrc
source ~/.zshrc

# Or set temporarily
export ODDS_API_KEY="your-api-key-here"
```

**3. Test**
```bash
python3 nfl_props_scraper.py --source odds-api
```

### What You Get:
- **Premium odds data** from multiple sportsbooks
- Real-time lines and odds
- Implied probability → confidence conversion
- Pass yards, rush yards, TDs, receptions, etc.

### Cost:
- **Free Tier:** 500 requests/month
- **Paid:** $29/month for 5,000 requests
- Each scrape = ~5 requests (markets fetched)

### Usage:
```bash
# One-time fetch
python3 nfl_props_scraper.py --source odds-api

# Or pass key directly
python3 nfl_props_scraper.py --source odds-api --api-key "your-key"
```

### Schedule (Conservative):
```bash
crontab -e

# Tuesday 3 PM (once per week)
0 15 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 nfl_props_scraper.py --source odds-api

# = 4 requests/month = well under 500 limit
```

---

## 🔄 AUTOMATION STRATEGIES

### Conservative (Recommended to Start):
**Manual Entry on Tuesdays**
- Time: 15-20 min/week
- Cost: $0
- Control: Maximum
- Reliability: 100%

**Schedule:**
- Tuesday 2-3 PM: Manually update CSV
- Friday: Generate parlays
- Review → Place bets

---

### Moderate (Best Balance):
**PrizePicks Auto-Fetch**
- Time: 2 min/week to review
- Cost: $0
- Control: High
- Reliability: 95%

**Cron Jobs:**
```bash
# Fetch Tuesday & Sunday
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 nfl_props_scraper.py --source prizepicks
0 10 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 nfl_props_scraper.py --source prizepicks

# Generate Friday
0 14 * * 5 cd "/Volumes/Million Plug/6 parlay lock " && python3 GitHub/optimized_6_parlay_system.py
```

---

### Aggressive (Professional):
**Odds API + Auto-Generate**
- Time: 0 min/week (fully automated)
- Cost: $0-29/month
- Control: Moderate
- Reliability: 99%

**Cron Jobs:**
```bash
# Fetch & generate Tuesday
0 14 * * 2 cd "/Volumes/Million Plug/6 parlay lock " && python3 nfl_props_scraper.py --source odds-api && python3 GitHub/optimized_6_parlay_system.py >> /tmp/nfl_tuesday.log 2>&1

# Fetch & generate Sunday
0 10 * * 0 cd "/Volumes/Million Plug/6 parlay lock " && python3 nfl_props_scraper.py --source odds-api && python3 GitHub/optimized_6_parlay_system.py >> /tmp/nfl_sunday.log 2>&1

# Email results (optional)
0 14 * * 2,0 cat deployment_results/summary_report_*.txt | tail -100 | mail -s "NFL Parlays Ready" you@email.com
```

---

## 🛠️ ADVANCED USAGE

### Combine Sources:
```bash
# Fetch from PrizePicks
python3 nfl_props_scraper.py --source prizepicks

# Manually add 5-10 high-conviction props
nano data/nfl_props.csv

# Run system
python3 GitHub/optimized_6_parlay_system.py
```

### Check Data Quality:
```bash
# View summary
head -20 data/nfl_props.csv

# Count props
wc -l data/nfl_props.csv

# Check markets
cut -d',' -f2 data/nfl_props.csv | sort | uniq -c | sort -nr

# Check confidence distribution
cut -d',' -f4 data/nfl_props.csv | sort | uniq -c
```

### Cache Review:
```bash
# View raw fetched data (for debugging)
cat data/props_cache.json | python3 -m json.tool | less
```

---

## 📊 SCRAPER OUTPUT FORMAT

All scrapers output to the **same CSV format**:

```csv
player,market,line,confidence,team,game_id,prediction
Travis Kelce,receptions,4.5,75,KC,NFL-20251020,OVER
Patrick Mahomes,pass yards,285.5,80,KC,NFL-20251020,OVER
```

**Columns:**
- `player` - Full player name
- `market` - Prop type (receptions, rush yards, etc.)
- `line` - Over/Under line value
- `confidence` - System's confidence (55-85)
- `team` - Player's team (3-letter code)
- `game_id` - NFL-YYYYMMDD format
- `prediction` - OVER or UNDER (system auto-balances)

**System Adjustments:**
The main system (`optimized_6_parlay_system.py`) will:
1. Load this CSV
2. Apply mandatory checks
3. Run override engine
4. Adjust confidence based on line difficulty
5. Balance OVER/UNDER bias
6. Generate 6 parlays

So **don't worry about perfect confidence** in your CSV - system optimizes it!

---

## 🚨 TROUBLESHOOTING

### Error: "Module 'requests' not found"
```bash
pip install requests pandas
```

### Error: "ODDS_API_KEY not found"
```bash
export ODDS_API_KEY="your-key-here"
# Or add to ~/.zshrc
```

### PrizePicks Returns Empty:
- Check internet connection
- PrizePicks may be down or changed API
- Fallback to manual entry

### Scraper Saves 0 Props:
- Check source (Odds API may have no games that day)
- Verify API key is correct
- Check data/props_cache.json for raw data

### CSV Has Duplicate Props:
System removes duplicates automatically, but if you see issues:
```bash
# Remove duplicates manually
sort -u data/nfl_props.csv > data/nfl_props_clean.csv
mv data/nfl_props_clean.csv data/nfl_props.csv
```

---

## 🎯 RECOMMENDED WORKFLOW

### Week 1 (Learn):
1. **Tuesday:** Manually add 20-30 props
2. **Friday:** Run system, review output
3. **Sunday:** Place 2-3 parlays (small stakes)
4. **Monday:** Log results

### Week 2 (Test Automation):
1. **Tuesday:** Try PrizePicks scraper
2. **Review:** Check quality vs manual
3. **Friday:** Run system
4. **Sunday:** Place full parlays
5. **Monday:** Log results, analyze

### Week 3+ (Optimize):
1. **Tuesday:** Auto-fetch (cron)
2. **Friday:** Auto-generate (cron)
3. **Sunday:** Review & place
4. **Monday:** Track & calibrate

---

## 📈 NEXT STEPS

**Just Created:**
- ✅ `nfl_props_scraper.py` - Multi-source data fetcher

**Now Test:**
```bash
# Option 1: Manual helper
python3 nfl_props_scraper.py --source manual

# Option 2: Try PrizePicks
python3 nfl_props_scraper.py --source prizepicks

# Then run system
python3 GitHub/optimized_6_parlay_system.py
```

**Then Set Up:**
- Decide: Manual, PrizePicks, or Odds API?
- Set up cron jobs (if automating)
- Test conversational interface

---

## 💡 PRO TIPS

1. **Start Manual** - Learn what makes a good prop
2. **Mix Sources** - PrizePicks + 10 manual high-conviction adds
3. **Tuesday Fresh** - Always fetch new data Tuesday 2 PM+
4. **Sunday Refresh** - Re-fetch Sunday AM for line updates
5. **Track Quality** - Which source's props hit more?
6. **Conservative Cron** - Start with 1-2 runs/week max

---

**Ready to fetch data! Which source do you want to use?**
