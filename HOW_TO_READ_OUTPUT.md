# 📊 HOW TO READ YOUR BETTING SHEET

**Date:** October 16, 2025
**Purpose:** Understand exactly what to bet from the system output

---

## 🎯 QUICK START - Where to Look

### 1. **Summary Report** (Easiest to Read)
**File:** `deployment_results/summary_report_TIMESTAMP.txt`

This is your **betting sheet** - just read and place bets directly from this file.

**Example:**
```
### 🔒 LOCK 1 - "THE CRUSHER" ($4.0 stake)
Combined Probability: 21.7%
------------------------------------------------------------
1. D.J. Moore               Rush Yards           O24.5   (64.7%)
2. Keon Coleman             Receptions           O2.5    (74.1%)
3. Bijan Robinson + James Cook Rush+Rec Tds (Combo) U1.5    (70.0%)
4. Jayden Daniels           Pass+Rush Yds        O309.5  (64.7%)
```

**How to Read:**
- **LOCK 1** = Parlay #1 (highest confidence tier available)
- **$4.0 stake** = Bet exactly $4.00 on this 4-leg parlay
- **Combined Probability: 21.7%** = System's estimated hit rate
- **Each line** = One leg of the parlay

**Each Leg Breakdown:**
```
D.J. Moore    Rush Yards    O24.5    (64.7%)
│             │             │        │
Player        Market        Line     Confidence
```

- **Player:** Who you're betting on
- **Market:** What stat you're betting
- **O24.5:** OVER 24.5 yards (U = UNDER)
- **(64.7%):** System confidence in this pick

---

## 📋 CSV FORMAT (For Spreadsheets)

**File:** `deployment_results/real_names_betting_sheet.csv`

Open in Excel/Google Sheets for detailed analysis.

### Column Guide:

| Column | What It Means | Example |
|--------|---------------|---------|
| `parlay` | Parlay identifier | LOCK2 |
| `leg` | Leg number (1-4) | 1 |
| `player` | Player name | D.J. Moore |
| `market` | Prop type | rush yards |
| `line` | Over/Under line | 24.5 |
| `prediction` | OVER or UNDER | OVER |
| `confidence` | Final confidence % | 64.7% |
| `source_confidence` | Original confidence | 70.0% |
| `confidence_delta` | Adjustment made | -5.3% |
| `source_prediction` | Original prediction | OVER |
| `pred_changed` | ✓ if flipped | ✓ (if changed) |
| `team` | Player's team | CHI |
| `stake` | Amount to bet | $4.00 |
| `parlay_name` | Descriptive name | THE CRUSHER |
| `combined_probability` | Parlay hit rate | 21.7% |

### Key Columns for Betting:

**Essential (Use These to Place Bets):**
1. `parlay` - Which parlay
2. `player` - Who
3. `market` - What stat
4. `line` - Over/Under value
5. `prediction` - OVER or UNDER
6. `stake` - How much to bet

**Analysis (Review Before Betting):**
1. `confidence` - How confident system is
2. `pred_changed` - ✓ means system flipped OVER→UNDER for balance
3. `confidence_delta` - Shows adjustment from source
4. `combined_probability` - Overall parlay hit rate

---

## 🔍 WHAT TO LOOK FOR BEFORE BETTING

### ✅ Good Signs:

1. **High Confidence (70%+)**
   ```
   D'Andre Swift    Receptions    O3.0    (80.8%)
   ```
   - This is a strong pick with 80.8% confidence

2. **Reasonable Lines**
   ```
   Keon Coleman    Receptions    O2.5    (74.1%)
   ```
   - Over 2.5 receptions is achievable

3. **Market Diversity**
   ```
   LOCK 2: Rush Yards, Receptions, TDs, Pass+Rush Yds
   ```
   - Multiple market types = less correlation risk

4. **Confidence Delta Near Zero**
   ```
   confidence: 74.1% | source: 74.0% | delta: +0.1%
   ```
   - System agreed with original confidence

### ⚠️ Warning Signs:

1. **Low Confidence (<65%)**
   ```
   D.J. Moore    Longest Reception    O24.5    (50.2%)
   ```
   - System is unsure about this pick
   - Consider skipping or reducing stake

2. **Large Negative Delta**
   ```
   confidence: 50.0% | source: 74.0% | delta: -24.0%
   ```
   - System reduced confidence significantly
   - Review why (check JSON for override reason)

3. **Prediction Changed (✓)**
   ```
   pred_changed: ✓ | source: OVER | final: UNDER
   ```
   - System flipped this for bias balance
   - Still valid but review rationale

4. **Extreme Lines**
   ```
   Jayden Daniels    Pass+Rush Yds    O309.5    (64.7%)
   ```
   - Very high line = harder to hit
   - Confidence should be extra high for these

---

## 💰 STAKE GUIDE

### Tier-Based Stakes (Default):

| Tier | Confidence | Stake | Why |
|------|------------|-------|-----|
| 1 | 80%+ | $5.00 | ELITE picks - bet big |
| 2 | 75-80% | $4.00 | Strong confidence |
| 3 | 70-75% | $3.50 | Above average |
| 4 | 65-70% | $3.00 | Solid plays |
| 5 | 60-65% | $2.50 | Moderate confidence |
| 6 | 55-60% | $2.00 | Minimum threshold |

**Total:** ~$15-20 per session

### Your Current Output:

```
LOCK2 (Tier 2): $4.00 stake
LOCK3 (Tier 3): $3.50 stake
LOCK4 (Tier 4): $3.00 stake
LOCK5 (Tier 5): $2.50 stake
LOCK6 (Tier 6): $2.00 stake
---
TOTAL: $15.00
```

**Note:** Tier 1 was skipped because no props had 80%+ confidence.

---

## 🎲 HOW TO PLACE THE BETS

### Step-by-Step for Each Parlay:

**Example: LOCK2 - THE CRUSHER**

1. **Open Sportsbook** (DraftKings, FanDuel, etc.)

2. **Navigate to Parlay Builder**

3. **Add Leg 1:**
   - Find: D.J. Moore (CHI)
   - Market: Rush Yards
   - Select: OVER 24.5

4. **Add Leg 2:**
   - Find: Keon Coleman (BUF)
   - Market: Receptions
   - Select: OVER 2.5

5. **Add Leg 3:**
   - Find: Bijan Robinson + James Cook (combo prop)
   - Market: Rush+Rec TDs Combined
   - Select: UNDER 1.5

6. **Add Leg 4:**
   - Find: Jayden Daniels (WAS)
   - Market: Pass+Rush Yards
   - Select: OVER 309.5

7. **Enter Stake:** $4.00

8. **Review Parlay:**
   - Verify all 4 legs correct
   - Verify OVER/UNDER directions
   - Check total odds
   - Confirm stake amount

9. **Place Bet**

10. **Track It:**
    ```bash
    python3 GitHub/talk_to_system.py
    # Type: "log bet LOCK2 $4.00"
    ```

### Repeat for Each Parlay (LOCK3, LOCK4, LOCK5, LOCK6)

---

## 🚨 COMMON MISTAKES TO AVOID

### 1. **Wrong OVER/UNDER**
❌ WRONG: Betting OVER when sheet says UNDER
✅ RIGHT: Always match prediction column exactly

### 2. **Wrong Line**
❌ WRONG: Sportsbook shows 3.5, you bet it anyway
✅ RIGHT: Line must match exactly (or be better)
   - For OVER: Equal or lower is OK (O2.5 → O2.0 = better)
   - For UNDER: Equal or higher is OK (U24.5 → U25.0 = better)

### 3. **Mixing Up Players**
❌ WRONG: D.J. Moore (Panthers) instead of D.J. Moore (Bears)
✅ RIGHT: Always verify team (CHI, WAS, BUF, etc.)

### 4. **Adding Extra Legs**
❌ WRONG: "I'll add one more pick to boost odds!"
✅ RIGHT: Bet exactly as shown - system optimized these combinations

### 5. **Ignoring Prediction Changes**
⚠️ WARNING: If you see `pred_changed: ✓`, system flipped OVER→UNDER
✅ RIGHT: Trust the final prediction, not the source

---

## 📊 UNDERSTANDING COMBINED PROBABILITY

**What It Means:**
```
Combined Probability: 21.7%
```
This is the system's estimate that **all 4 legs hit**.

**Math:**
```
Leg 1: 64.7% × Leg 2: 74.1% × Leg 3: 70.0% × Leg 4: 64.7% = 21.7%
```

**Interpretation:**
- **20-25%:** Strong 4-leg parlay (expect 1 in 4-5 to hit)
- **15-20%:** Moderate 4-leg parlay (expect 1 in 5-7 to hit)
- **10-15%:** Risky 4-leg parlay (expect 1 in 7-10 to hit)
- **<10%:** Very risky (avoid unless high payout justifies)

**Your Parlays:**
```
LOCK2: 21.7% = Strong
LOCK3: 23.7% = Very Strong
LOCK4: 19.3% = Solid
LOCK5: 23.7% = Very Strong
LOCK6: 14.7% = Moderate
```

**Expected Hits:** With 5 parlays averaging ~20%, expect 1-2 to hit.

---

## 🧠 TRANSPARENCY COLUMNS (Advanced)

These columns show **how the system adjusted** the original data:

### `source_confidence` vs `confidence`
Shows if system boosted or reduced confidence:
```
source_confidence: 70.0%
confidence: 80.8%
confidence_delta: +6.8%
```
**Reason:** System added +6.8% due to:
- Mandatory checks passed
- Line favorability (low line for OVER)
- Market multiplier applied

### `source_prediction` vs `prediction`
Shows if system flipped OVER↔UNDER:
```
source_prediction: OVER
prediction: UNDER
pred_changed: ✓
```
**Reason:** Bias balancing (too many OVERS in original data)

### Why This Matters:
- **Transparency:** You see every adjustment
- **Trust:** System doesn't hide changes
- **Analysis:** Track which adjustments work best

---

## 📁 FILE LOCATIONS

All output saved to: `/Volumes/Million Plug/6 parlay lock /deployment_results/`

### Files Generated Each Run:

1. **`real_names_betting_sheet.csv`**
   - Full data in spreadsheet format
   - Open in Excel/Google Sheets
   - Best for detailed analysis

2. **`parlay_locks_TIMESTAMP.json`**
   - Complete technical details
   - Includes override reasons, check results
   - For debugging and advanced analysis

3. **`summary_report_TIMESTAMP.txt`**
   - Human-readable betting sheet
   - **USE THIS TO PLACE BETS**
   - Clean, simple format

### Latest Files (Oct 16, 2025):
```
real_names_betting_sheet.csv
parlay_locks_20251016_035638.json
summary_report_20251016_035638.txt
```

---

## ✅ PRE-BET CHECKLIST

Before placing any bets, verify:

### 1. **Data Freshness**
```bash
ls -lh data/nfl_props.csv
# Should be <3 days old for weekend games
```

### 2. **Review Each Parlay**
- [ ] All player names correct
- [ ] All teams verified
- [ ] All OVER/UNDER directions match
- [ ] All lines match or are better
- [ ] Stakes are comfortable amounts

### 3. **Conviction Check**
Ask yourself: "Would I bet this WITHOUT the system?"
- If NO on multiple legs → Skip parlay
- If YES on all legs → Strong bet
- If UNSURE → Reduce stake 50%

### 4. **Bankroll Check**
```bash
python3 GitHub/talk_to_system.py
# Type: "bankroll"
```
- Verify you can afford total stake
- System defaults to $15-20 total
- Never bet more than 5% bankroll per day

### 5. **Correlation Review**
Check CSV for same game props:
```csv
LOCK2,1,D.J. Moore,rush yards,24.5,OVER,...,CHI
LOCK2,3,D.J. Moore,receiving yards,19.5,OVER,...,CHI
```
**Warning:** Same player = correlation risk
**Note:** System already accounts for this, but good to be aware

---

## 🎯 EXAMPLE: PLACING LOCK2 - THE CRUSHER

### Summary Report Says:
```
### 🔒 LOCK 2 - "THE CRUSHER" ($4.0 stake)
Combined Probability: 21.7%
------------------------------------------------------------
1. D.J. Moore               Rush Yards           O24.5   (64.7%)
2. Keon Coleman             Receptions           O2.5    (74.1%)
3. Bijan Robinson + James Cook Rush+Rec Tds (Combo) U1.5    (70.0%)
4. Jayden Daniels           Pass+Rush Yds        O309.5  (64.7%)
```

### In Your Sportsbook:

**Leg 1:**
- Player: D.J. Moore (Chicago Bears)
- Prop: Rushing Yards
- Selection: OVER 24.5
- Confidence: 64.7%

**Leg 2:**
- Player: Keon Coleman (Buffalo Bills)
- Prop: Receptions
- Selection: OVER 2.5
- Confidence: 74.1%

**Leg 3:**
- Players: Bijan Robinson (ATL) + James Cook (BUF)
- Prop: Combined Rush+Rec Touchdowns
- Selection: UNDER 1.5
- Confidence: 70.0%
- **Note:** This is a combo prop - find on "Same Game Parlay" or "Player Combos"

**Leg 4:**
- Player: Jayden Daniels (Washington Commanders)
- Prop: Passing + Rushing Yards
- Selection: OVER 309.5
- Confidence: 64.7%

**Bet Slip:**
- Type: 4-Leg Parlay
- Stake: $4.00
- Expected Hit Rate: ~21.7%

**Before Submitting:**
1. ✅ All 4 legs added
2. ✅ All OVER/UNDER correct
3. ✅ All lines match (or better)
4. ✅ Stake is $4.00
5. ✅ Teams verified

**PLACE BET** ✓

---

## 📈 AFTER PLACING BETS

### Track Each Bet:
```bash
python3 GitHub/talk_to_system.py

# Log each parlay placed
log bet LOCK2 $4.00
log bet LOCK3 $3.50
log bet LOCK4 $3.00
log bet LOCK5 $2.50
log bet LOCK6 $2.00

# Check bankroll
bankroll
```

### Monitor Games:
- Watch games or check scores
- Track which legs hit/miss
- Note any patterns

### Log Results (Monday):
```bash
python3 GitHub/talk_to_system.py

# Winning parlays
log win LOCK3 $25.00

# Losing parlays
log loss LOCK2 $4.00
log loss LOCK4 $3.00
log loss LOCK5 $2.50
log loss LOCK6 $2.00

# Check updated bankroll
bankroll
```

---

## 🔥 FINAL TIPS

### DO:
✅ Read entire summary report before betting
✅ Verify every line matches sportsbook
✅ Double-check OVER/UNDER directions
✅ Start with smaller stakes while learning
✅ Track every result meticulously
✅ Review confidence deltas for red flags

### DON'T:
❌ Blindly bet without reviewing
❌ Change stakes without reason
❌ Add legs to "improve" parlays
❌ Ignore prediction changes (✓)
❌ Bet lines that don't match
❌ Skip bankroll tracking

### REMEMBER:
- **Zero overlap** = Each pick used once
- **Tier-based stakes** = Higher confidence = higher stake
- **Bias balanced** = ~55% overs / 45% unders
- **Market diversity** = Max 2 props per market type
- **Conviction betting** = Fewer, stronger plays

---

## 📞 QUICK REFERENCE CARD

**Print This and Keep Near Your Laptop:**

```
┌─────────────────────────────────────────────────────────┐
│           BETTING SHEET QUICK REFERENCE                  │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  FILE TO USE: summary_report_TIMESTAMP.txt               │
│                                                           │
│  FORMAT: Player | Market | Line | Prediction | (Conf%)  │
│                                                           │
│  STAKES:                                                  │
│    Tier 1: $5.00  (80%+)                                 │
│    Tier 2: $4.00  (75-80%)                               │
│    Tier 3: $3.50  (70-75%)                               │
│    Tier 4: $3.00  (65-70%)                               │
│    Tier 5: $2.50  (60-65%)                               │
│    Tier 6: $2.00  (55-60%)                               │
│                                                           │
│  VERIFY BEFORE BETTING:                                   │
│    ✓ Player name & team                                  │
│    ✓ Market type                                         │
│    ✓ Line (exact or better)                              │
│    ✓ OVER or UNDER                                       │
│    ✓ Stake amount                                        │
│                                                           │
│  LINE MATCHING RULES:                                     │
│    OVER: Bet equal or LOWER line (O2.5 → O2.0 OK)       │
│    UNDER: Bet equal or HIGHER line (U24.5 → U25.0 OK)   │
│                                                           │
│  TRACK RESULTS:                                           │
│    python3 GitHub/talk_to_system.py                      │
│    > log win LOCK2 $25.00                                │
│    > log loss LOCK3 $4.00                                │
│    > bankroll                                            │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

---

**You're ready to bet! Any questions about the output format?**
