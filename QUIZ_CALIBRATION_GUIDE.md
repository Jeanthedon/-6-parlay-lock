# 🎯 Quiz-Based Confidence Calibration System

## Overview
The quiz calibration system uses your NFL Props Quiz performance to automatically adjust confidence scores in the 6 Parlay Lock system.

## Quick Start

### 1. Take the Quiz
```bash
python3 nfl_props_quiz.py
```
- Answer 100 NFL player prop questions (O/U)
- Get immediate feedback on each answer
- Receive final grade (A-F) and detailed breakdown

### 2. Run Calibration
```bash
python3 quiz_calibrator.py
```
- Analyzes your quiz results by stat type
- Generates confidence multipliers based on performance
- Saves calibration to `data/override/quiz_calibration.json`

### 3. System Auto-Applies
The main parlay system automatically detects and applies quiz calibration:
```bash
python3 optimized_6_parlay_system.py
```
Your confidence scores are now personalized based on your strengths!

## How It Works

### Performance → Multipliers
```
Quiz Accuracy          Confidence Multiplier    Effect
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
90%+ (Expert)     →    1.10x                   +10% boost
80-89% (Strong)   →    1.05x                   +5% boost
70-79% (Neutral)  →    1.00x                   No change
60-69% (Weak)     →    0.95x                   -5% reduction
<60% (Very Weak)  →    0.90x                   -10% reduction
```

### Stat-Specific Calibration
Each prop type is calibrated independently:
- **Passing Yards** - Calibrated based on QB prop questions
- **Rushing Yards** - Calibrated based on RB prop questions  
- **Receiving Yards** - Calibrated based on WR/TE prop questions
- **Receptions** - Calibrated based on reception prop questions
- **Passing TDs** - Calibrated based on TD prop questions

### Example
If you scored:
- **95% on Passing Yards** → All QB passing props get **+10% confidence**
- **65% on Rushing Yards** → All RB rushing props get **-5% confidence**
- **82% on Receptions** → All reception props get **+5% confidence**

This personalizes the system to YOUR strengths!

## Files Created

### Quiz Results
`data/quiz_results_YYYYMMDD_HHMMSS.json`
- Complete quiz results with all answers
- Timestamp, score, percentage, grade
- Used for tracking improvement over time

### Calibration File
`data/override/quiz_calibration.json`
```json
{
  "timestamp": "2025-10-18T12:00:00",
  "overall_quiz_score": 82,
  "stat_multipliers": {
    "Passing Yards": {
      "multiplier": 1.10,
      "accuracy": 92.5,
      "level": "🌟 EXPERT"
    },
    "Rushing Yards": {
      "multiplier": 0.95,
      "accuracy": 68.2,
      "level": "⚠️  WEAK"
    }
  }
}
```

### Calibrated Props (Optional)
`data/nfl_props_calibrated.csv`
- Props with quiz adjustments applied
- Includes `quiz_multiplier` and `pre_quiz_confidence` columns
- Shows exactly how each prop was adjusted

## Integration with Main System

### Automatic Application
When you run `optimized_6_parlay_system.py`, it automatically:
1. Checks for `quiz_calibration.json`
2. Loads your stat-specific multipliers
3. Applies adjustments during data loading
4. Preserves original confidence in `pre_quiz_confidence` column

### Manual Application
```python
from quiz_calibrator import QuizCalibrator
import pandas as pd

calibrator = QuizCalibrator()
props_df = pd.read_csv("data/nfl_props.csv")
calibrated_df = calibrator.apply_calibration_to_props(props_df)
```

## Tracking Improvement

### Retake Quiz Regularly
```bash
# Take quiz weekly to track learning
python3 nfl_props_quiz.py
python3 quiz_calibrator.py
```

### Compare Results
All quiz results are saved with timestamps in `data/`:
```bash
ls -la data/quiz_results_*.json
```

### View Trends
```bash
# See all your quiz scores
for file in data/quiz_results_*.json; do
  echo "$file: $(jq -r '.score' $file)/100"
done
```

## Best Practices

### 1. Honest Answers
- Don't look up stats during the quiz
- Trust your gut instinct
- The goal is to calibrate YOUR knowledge, not Google's

### 2. Regular Updates
- Retake quiz every 1-2 weeks
- Update calibration after each quiz
- Track your improvement over time

### 3. Focus on Weak Areas
After quiz, review stats where you scored <70%:
- Study those player types more
- Watch more games featuring those positions
- Pay attention to matchups for those stats

### 4. Validate Results
After using calibrated system:
- Track actual parlay results
- Compare to pre-calibration performance
- Adjust study focus based on wins/losses

## Advanced Usage

### Custom Calibration Ranges
Edit `quiz_calibrator.py` to adjust multiplier ranges:
```python
if accuracy >= 90:
    multiplier = 1.15  # More aggressive boost
elif accuracy >= 80:
    multiplier = 1.08  # Moderate boost
# ... etc
```

### Stat Type Mapping
Customize how markets map to quiz stats in `_map_market_to_stat()`:
```python
if 'custom_stat' in market_lower:
    return 'Custom Stat Type'
```

### Confidence Bounds
Calibrated confidence is clamped to 55-95% range to prevent extremes.
Adjust in `apply_calibration_to_props()`:
```python
calibrated_conf = max(50.0, min(98.0, calibrated_conf))  # Wider range
```

## Troubleshooting

### "No quiz results found"
**Solution**: Run `python3 nfl_props_quiz.py` first to create results

### "Quiz calibration skipped"
**Solution**: Check that `quiz_calibration.json` exists in `data/override/`

### No effect on confidence scores
**Check**: 
1. `quiz_multiplier` column exists in DataFrame?
2. Market names match between props and quiz stats?
3. Calibration file timestamp is recent?

### All multipliers are 1.0x
**Reason**: You scored 70-79% on all stat types (neutral range)
**Solution**: Retake quiz and try to score higher or lower to trigger adjustments

## Philosophy

**The system trusts your expertise.**

If you consistently predict passing yards correctly (90%+ quiz accuracy), the system assumes you have an edge in that area and BOOSTS your confidence on QB props.

If you struggle with rushing yards (60% quiz accuracy), the system assumes books might have an edge and REDUCES your confidence on RB props.

This creates a **personalized betting system** tuned to YOUR strengths.

---

**Questions?** Check the quiz source code or system logs for details.
