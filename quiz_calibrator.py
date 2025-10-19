#!/usr/bin/env python3
"""
Quiz-Based Confidence Calibration
Uses NFL Props Quiz results to calibrate prediction confidence scores
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import pandas as pd


class QuizCalibrator:
    """Calibrate confidence scores based on quiz performance"""
    
    def __init__(self):
        self.quiz_results_dir = "data/quiz_results"
        self.calibration_file = "data/override/quiz_calibration.json"
        self.ensure_directories()
        
    def ensure_directories(self):
        """Create necessary directories"""
        os.makedirs(self.quiz_results_dir, exist_ok=True)
        os.makedirs("data/override", exist_ok=True)
    
    def load_latest_quiz_results(self) -> Optional[Dict]:
        """Load the most recent quiz results"""
        try:
            # Find all quiz result files
            files = [f for f in os.listdir("data") if f.startswith("quiz_results_")]
            if not files:
                print("⚠️  No quiz results found. Run nfl_props_quiz.py first!")
                return None
            
            # Get most recent
            latest = sorted(files)[-1]
            filepath = os.path.join("data", latest)
            
            with open(filepath, 'r') as f:
                results = json.load(f)
            
            print(f"📊 Loaded quiz results from: {latest}")
            return results
            
        except Exception as e:
            print(f"❌ Error loading quiz results: {e}")
            return None
    
    def analyze_performance_by_stat(self, results: Dict) -> Dict[str, float]:
        """Analyze quiz performance by stat type"""
        stat_performance = {}
        
        # Group answers by stat type
        for answer in results['answers']:
            # Get the question details from quiz
            # We need to reload questions to get stat types
            from nfl_props_quiz import NFLPropsQuiz
            quiz = NFLPropsQuiz()
            q = quiz.questions[answer['question']]
            
            stat = q['stat']
            if stat not in stat_performance:
                stat_performance[stat] = {'correct': 0, 'total': 0}
            
            stat_performance[stat]['total'] += 1
            if answer['is_correct']:
                stat_performance[stat]['correct'] += 1
        
        # Calculate accuracy percentages
        accuracy_by_stat = {}
        for stat, counts in stat_performance.items():
            accuracy = (counts['correct'] / counts['total'] * 100) if counts['total'] > 0 else 50.0
            accuracy_by_stat[stat] = accuracy
        
        return accuracy_by_stat
    
    def calculate_confidence_multipliers(self, accuracy_by_stat: Dict[str, float]) -> Dict[str, float]:
        """
        Convert quiz accuracy to confidence multipliers
        
        Logic:
        - 90%+ accuracy → 1.10 multiplier (boost confidence by 10%)
        - 80-89% accuracy → 1.05 multiplier (boost by 5%)
        - 70-79% accuracy → 1.00 multiplier (neutral)
        - 60-69% accuracy → 0.95 multiplier (reduce by 5%)
        - Below 60% → 0.90 multiplier (reduce by 10%)
        """
        multipliers = {}
        
        for stat, accuracy in accuracy_by_stat.items():
            if accuracy >= 90:
                multiplier = 1.10
                level = "🌟 EXPERT"
            elif accuracy >= 80:
                multiplier = 1.05
                level = "✅ STRONG"
            elif accuracy >= 70:
                multiplier = 1.00
                level = "➡️  NEUTRAL"
            elif accuracy >= 60:
                multiplier = 0.95
                level = "⚠️  WEAK"
            else:
                multiplier = 0.90
                level = "❌ VERY WEAK"
            
            multipliers[stat] = {
                'multiplier': multiplier,
                'accuracy': accuracy,
                'level': level
            }
        
        return multipliers
    
    def save_calibration(self, multipliers: Dict[str, Dict], overall_score: int):
        """Save calibration multipliers to file"""
        calibration = {
            'timestamp': datetime.now().isoformat(),
            'overall_quiz_score': overall_score,
            'stat_multipliers': multipliers,
            'note': 'Confidence multipliers based on NFL Props Quiz performance'
        }
        
        try:
            with open(self.calibration_file, 'w') as f:
                json.dump(calibration, f, indent=2)
            print(f"\n💾 Calibration saved to: {self.calibration_file}")
        except Exception as e:
            print(f"❌ Error saving calibration: {e}")
    
    def apply_calibration_to_props(self, props_df: pd.DataFrame) -> pd.DataFrame:
        """Apply quiz-based calibration to prop predictions"""
        
        # Load calibration
        if not os.path.exists(self.calibration_file):
            print("⚠️  No calibration file found. Using default multipliers.")
            return props_df
        
        try:
            with open(self.calibration_file, 'r') as f:
                calibration = json.load(f)
            
            multipliers = calibration['stat_multipliers']
            
            # Apply multipliers based on market/stat type
            props_df['quiz_multiplier'] = 1.0
            props_df['pre_quiz_confidence'] = props_df['confidence'].copy()
            
            for idx, row in props_df.iterrows():
                market = row['market']
                
                # Match market to quiz stat type
                stat_key = self._map_market_to_stat(market)
                
                if stat_key in multipliers:
                    multiplier = multipliers[stat_key]['multiplier']
                    props_df.at[idx, 'quiz_multiplier'] = multiplier
                    
                    # Apply multiplier to confidence
                    original_conf = props_df.at[idx, 'confidence']
                    calibrated_conf = original_conf * multiplier
                    
                    # Keep within reasonable bounds (55-95%)
                    calibrated_conf = max(55.0, min(95.0, calibrated_conf))
                    props_df.at[idx, 'confidence'] = calibrated_conf
            
            print(f"\n✅ Applied quiz calibration from {calibration['timestamp'][:10]}")
            print(f"📊 Overall quiz score: {calibration['overall_quiz_score']}/100")
            
            return props_df
            
        except Exception as e:
            print(f"❌ Error applying calibration: {e}")
            return props_df
    
    def _map_market_to_stat(self, market: str) -> str:
        """Map market type to quiz stat type"""
        market_lower = market.lower().replace('_', ' ')
        
        # Mapping rules
        if 'pass' in market_lower and 'yard' in market_lower:
            return 'Passing Yards'
        elif 'pass' in market_lower and 'td' in market_lower:
            return 'Passing TDs'
        elif 'rush' in market_lower and 'yard' in market_lower:
            return 'Rushing Yards'
        elif 'receiv' in market_lower and 'yard' in market_lower:
            return 'Receiving Yards'
        elif 'reception' in market_lower:
            return 'Receptions'
        elif 'rec' in market_lower and 'yd' in market_lower:
            return 'Receiving Yards'
        elif 'rush' in market_lower and 'att' in market_lower:
            return 'Rushing Yards'
        else:
            return market  # Return as-is if no match
    
    def run_calibration(self) -> bool:
        """Main calibration workflow"""
        print("\n" + "="*60)
        print("🎯 QUIZ-BASED CONFIDENCE CALIBRATION")
        print("="*60 + "\n")
        
        # Load quiz results
        results = self.load_latest_quiz_results()
        if not results:
            return False
        
        # Analyze performance
        print("\n📊 Analyzing quiz performance by stat type...")
        accuracy_by_stat = self.analyze_performance_by_stat(results)
        
        # Calculate multipliers
        multipliers = self.calculate_confidence_multipliers(accuracy_by_stat)
        
        # Display results
        print("\n" + "="*60)
        print("📈 CALIBRATION RESULTS")
        print("="*60)
        print(f"\n{'Stat Type':<20} {'Accuracy':<12} {'Multiplier':<12} {'Level':<15}")
        print("-" * 60)
        
        for stat, data in sorted(multipliers.items()):
            print(f"{stat:<20} {data['accuracy']:>6.1f}%     "
                  f"{data['multiplier']:>6.2f}x      {data['level']}")
        
        # Overall score
        overall = results['score']
        print("\n" + "="*60)
        print(f"🎯 Overall Quiz Score: {overall}/100 ({results['percentage']}%)")
        print(f"📊 Grade: {results['grade']}")
        print("="*60)
        
        # Save calibration
        self.save_calibration(multipliers, overall)
        
        print("\n💡 How to use:")
        print("   1. Your confidence scores will now be adjusted based on your quiz performance")
        print("   2. Strong areas (80%+) get +5-10% confidence boost")
        print("   3. Weak areas (<70%) get -5-10% confidence reduction")
        print("   4. Re-take the quiz to update calibration\n")
        
        return True


def main():
    """Run calibration"""
    calibrator = QuizCalibrator()
    
    if calibrator.run_calibration():
        print("✅ Calibration complete!")
        
        # Offer to apply to current props
        print("\n" + "="*60)
        apply = input("Apply calibration to current NFL props? (y/n): ").strip().lower()
        
        if apply == 'y':
            # Load props
            props_file = "data/nfl_props.csv"
            if os.path.exists(props_file):
                print(f"\n📂 Loading props from: {props_file}")
                df = pd.read_csv(props_file)
                
                print(f"📊 Loaded {len(df)} props")
                
                # Apply calibration
                df_calibrated = calibrator.apply_calibration_to_props(df)
                
                # Save calibrated props
                output_file = "data/nfl_props_calibrated.csv"
                df_calibrated.to_csv(output_file, index=False)
                
                print(f"\n💾 Saved calibrated props to: {output_file}")
                print(f"✅ {len(df_calibrated)} props calibrated based on your quiz performance")
                
                # Show sample changes
                print("\n📊 Sample Calibration Changes:")
                print("-" * 80)
                sample = df_calibrated[df_calibrated['quiz_multiplier'] != 1.0].head(10)
                for _, row in sample.iterrows():
                    change = row['confidence'] - row['pre_quiz_confidence']
                    arrow = "📈" if change > 0 else "📉"
                    print(f"{arrow} {row['player']:<20} {row['market']:<20} "
                          f"{row['pre_quiz_confidence']:>5.1f}% → {row['confidence']:>5.1f}% "
                          f"({change:+.1f}%)")
            else:
                print(f"⚠️  Props file not found: {props_file}")
    else:
        print("❌ Calibration failed. Run nfl_props_quiz.py first!")


if __name__ == '__main__':
    main()
