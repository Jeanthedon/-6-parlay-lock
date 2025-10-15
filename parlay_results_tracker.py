#!/usr/bin/env python3
"""
PARLAY RESULTS TRACKER - Learning System
Tracks actual parlay results vs predictions for system learning
Automatically updates data/parlay_learning_history.json
"""

import json
from datetime import datetime
from typing import List, Dict, Any, Optional
import os

class ParlayResultsTracker:
    """Tracks parlay results and updates learning history"""
    
    def __init__(self):
        self.history_file = "data/parlay_learning_history.json"
        self.history = self._load_history()
    
    def _load_history(self) -> dict:
        """Load existing learning history"""
        if os.path.exists(self.history_file):
            with open(self.history_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_history(self):
        """Save learning history to file"""
        os.makedirs("data", exist_ok=True)
        with open(self.history_file, 'w') as f:
            json.dump(self.history, f, indent=2)
        print(f"💾 Updated learning history: {self.history_file}")
    
    def add_parlay_result(
        self,
        parlay_legs: List[Dict[str, Any]],
        actual_outcomes: Dict[str, Dict[str, float]],
        notes: str = ""
    ) -> str:
        """
        Add a parlay result to the learning history
        
        Args:
            parlay_legs: List of predicted plays with format:
                [
                    {
                        'player': 'Player Name',
                        'prop_type': 'Rush+Rec TDs',
                        'line': 0.5,
                        'recommendation': 'OVER',
                        'predicted_value': 0.87,
                        'confidence': 0.91
                    },
                    ...
                ]
            actual_outcomes: Dict mapping player names to actual stats:
                {
                    'Player Name': {
                        'Rush+Rec TDs': 1.0,  # Actual value
                        'Pass Completions': 23.0
                    },
                    ...
                }
            notes: Optional notes about the parlay
        
        Returns:
            timestamp: Unique identifier for this parlay entry
        """
        timestamp = datetime.now().isoformat()
        
        # Analyze each leg
        legs_analysis = []
        all_legs_hit = True
        
        for i, leg in enumerate(parlay_legs, 1):
            player = leg['player']
            prop_type = leg['prop_type']
            line = leg['line']
            recommendation = leg['recommendation']
            predicted = leg.get('predicted_value', line + 0.1)
            
            # Get actual outcome
            if player in actual_outcomes and prop_type in actual_outcomes[player]:
                actual = actual_outcomes[player][prop_type]
                
                # Determine if leg hit
                if recommendation == 'OVER':
                    leg_hit = actual > line
                else:  # UNDER
                    leg_hit = actual < line
                
                # Calculate error
                error = abs(predicted - actual)
                error_percentage = (error / max(predicted, 0.01)) * 100
                
                # Success/failure analysis
                if not leg_hit:
                    all_legs_hit = False
                    if actual == 0:
                        reason = "Complete failure - player got no production"
                    elif recommendation == 'OVER' and actual < line * 0.8:
                        reason = f"Significant underperformance - only reached {actual}/{line}"
                    elif recommendation == 'UNDER' and actual > line * 1.2:
                        reason = f"Significant overperformance - reached {actual}/{line}"
                    else:
                        reason = f"Close miss - reached {actual}/{line}"
                else:
                    if actual > predicted * 1.5:
                        reason = "Explosive performance - exceeded all expectations"
                    elif actual > predicted * 1.2:
                        reason = "Strong performance - well above line"
                    else:
                        reason = "Performance as expected"
                
                legs_analysis.append({
                    'leg_number': i,
                    'player': player,
                    'prop': f"{prop_type} {recommendation[0]}{line}",
                    'predicted': predicted,
                    'actual': actual,
                    'result': 'HIT' if leg_hit else 'MISS',
                    'error': error,
                    'error_percentage': error_percentage,
                    'reason': reason
                })
            else:
                # Missing data
                legs_analysis.append({
                    'leg_number': i,
                    'player': player,
                    'prop': f"{prop_type} {recommendation[0]}{line}",
                    'predicted': predicted,
                    'actual': None,
                    'result': 'UNKNOWN',
                    'error': None,
                    'error_percentage': None,
                    'reason': 'No actual data available'
                })
                all_legs_hit = False
        
        # Determine overall result
        parlay_result = "WIN" if all_legs_hit else "LOSS"
        
        # Extract failure points and success factors
        failure_points = []
        success_factors = []
        
        for leg_analysis in legs_analysis:
            if leg_analysis['result'] == 'MISS' and leg_analysis['actual'] is not None:
                failure_points.append({
                    'leg': leg_analysis['leg_number'],
                    'player': leg_analysis['player'],
                    'reason': leg_analysis['reason'],
                    'component_blame': {
                        'projection_engine': 0.4,
                        'intelligence_layer': 0.3,
                        'variance': 0.3
                    }
                })
            elif leg_analysis['result'] == 'HIT':
                success_factors.append({
                    'leg': leg_analysis['leg_number'],
                    'player': leg_analysis['player'],
                    'success_reason': leg_analysis['reason']
                })
        
        # Create learning entry
        learning_entry = {
            'timestamp': timestamp,
            'parlay_data': {
                'legs': [
                    {
                        'player_id': leg.get('player_id', 'unknown'),
                        'player_name': leg['player'],
                        'prop_type': leg['prop_type'],
                        'line': leg['line'],
                        'predicted_value': leg.get('predicted_value', leg['line'] + 0.1)
                    }
                    for leg in parlay_legs
                ]
            },
            'result': parlay_result,
            'actual_outcomes': actual_outcomes,
            'learning_analysis': {
                'legs_analysis': legs_analysis,
                'failure_points': failure_points,
                'success_factors': success_factors,
                'prediction_accuracy': {},
                'component_performance': {}
            },
            'notes': notes
        }
        
        # Add to history
        self.history[timestamp] = learning_entry
        self._save_history()
        
        # Display result
        self._display_result(learning_entry)
        
        return timestamp
    
    def _display_result(self, entry: dict):
        """Display a parlay result"""
        result_emoji = "✅" if entry['result'] == 'WIN' else "❌"
        
        print(f"\n{result_emoji} PARLAY RESULT: {entry['result']}")
        print("=" * 80)
        print(f"📅 Date: {entry['timestamp'][:10]}")
        print(f"🎯 Legs: {len(entry['parlay_data']['legs'])}")
        print()
        
        for leg_analysis in entry['learning_analysis']['legs_analysis']:
            status = "✅" if leg_analysis['result'] == 'HIT' else "❌"
            player = leg_analysis['player']
            prop = leg_analysis['prop']
            predicted = leg_analysis['predicted']
            actual = leg_analysis.get('actual', 'N/A')
            
            print(f"{status} {player}: {prop}")
            print(f"   Predicted: {predicted:.2f} | Actual: {actual}")
            if leg_analysis.get('reason'):
                print(f"   📝 {leg_analysis['reason']}")
            print()
    
    def get_performance_summary(self) -> dict:
        """Get overall system performance summary"""
        if not self.history:
            return {
                'total_parlays': 0,
                'wins': 0,
                'losses': 0,
                'win_rate': 0.0,
                'avg_legs': 0,
                'total_legs': 0,
                'legs_hit': 0,
                'leg_hit_rate': 0.0
            }
        
        wins = sum(1 for entry in self.history.values() if entry['result'] == 'WIN')
        losses = sum(1 for entry in self.history.values() if entry['result'] == 'LOSS')
        total_parlays = len(self.history)
        
        total_legs = 0
        legs_hit = 0
        
        for entry in self.history.values():
            for leg in entry['learning_analysis']['legs_analysis']:
                total_legs += 1
                if leg['result'] == 'HIT':
                    legs_hit += 1
        
        return {
            'total_parlays': total_parlays,
            'wins': wins,
            'losses': losses,
            'win_rate': (wins / total_parlays * 100) if total_parlays > 0 else 0,
            'avg_legs': total_legs / total_parlays if total_parlays > 0 else 0,
            'total_legs': total_legs,
            'legs_hit': legs_hit,
            'leg_hit_rate': (legs_hit / total_legs * 100) if total_legs > 0 else 0
        }
    
    def display_performance_summary(self):
        """Display system performance summary"""
        summary = self.get_performance_summary()
        
        print("\n📊 PARLAY LEARNING SYSTEM - PERFORMANCE SUMMARY")
        print("=" * 80)
        print(f"Total Parlays Tracked: {summary['total_parlays']}")
        print(f"Wins: {summary['wins']} | Losses: {summary['losses']}")
        print(f"Parlay Win Rate: {summary['win_rate']:.1f}%")
        print(f"Average Legs per Parlay: {summary['avg_legs']:.1f}")
        print(f"Total Legs: {summary['total_legs']} | Legs Hit: {summary['legs_hit']}")
        print(f"Individual Leg Hit Rate: {summary['leg_hit_rate']:.1f}%")
        print("=" * 80)


def main():
    """Example usage and testing"""
    tracker = ParlayResultsTracker()
    
    print("🏈 PARLAY RESULTS TRACKER - NFL SYSTEM")
    print("=" * 80)
    
    # Display current performance
    tracker.display_performance_summary()
    
    print("\n💡 USAGE INSTRUCTIONS:")
    print("=" * 80)
    print("To add a result for Saturday's parlays:")
    print()
    print("tracker = ParlayResultsTracker()")
    print("tracker.add_parlay_result(")
    print("    parlay_legs=[")
    print("        {")
    print("            'player': 'Drake Maye',")
    print("            'prop_type': 'Pass Completions',")
    print("            'line': 16.5,")
    print("            'recommendation': 'OVER',")
    print("            'predicted_value': 19.2,")
    print("            'confidence': 0.91")
    print("        },")
    print("        # ... more legs")
    print("    ],")
    print("    actual_outcomes={")
    print("        'Drake Maye': {'Pass Completions': 18.0},")
    print("        # ... more players")
    print("    }")
    print(")")
    print()
    print("🔍 Need help finding Saturday's exact parlays?")
    print("   Check: enhanced_analysis_NFL_week5_20251005_162056.json")


if __name__ == "__main__":
    main()
