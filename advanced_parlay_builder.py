#!/usr/bin/env python3
"""
ADVANCED PARLAY BUILDER - Real EV+ Correlation Analysis
Builds optimal parlays from live data with correlation matrices
"""

import pandas as pd
from itertools import combinations
from datetime import datetime
import json
from typing import Dict, List, Tuple, Union, Any

PlayData = Dict[str, Any]
ParlayStats = Dict[str, Union[float, int]]
ParlayData = Dict[str, Union[List[PlayData], ParlayStats]]

class AdvancedParlayBuilder:
    def __init__(self) -> None:
        self.correlation_matrix: Dict[Union[Tuple[str, str], str], float] = {
            # MLB correlations (real betting insights)
            ('hits', 'runs'): 0.65,
            ('hits', 'rbis'): 0.72,
            ('hits', 'total_bases'): 0.85,
            ('home_runs', 'rbis'): 0.78,
            ('home_runs', 'total_bases'): 0.89,
            ('strikeouts', 'hits'): -0.42,

            # NBA correlations
            ('points', 'rebounds'): -0.15,  # Guards vs Centers
            ('points', 'assists'): 0.35,
            ('assists', 'rebounds'): -0.25,
            ('points', '3pt_made'): 0.68,

            # Same player correlations (STRONG)
            'same_player': 0.95
        }

        self.min_parlay_size: int = 2
        self.max_parlay_size: int = 6
        self.min_combined_edge: float = 15.0  # 15%+ combined edge
        self.max_correlation_penalty: float = 0.3

    def load_actionable_plays(self, csv_file: str) -> List[PlayData]:
        """Load actionable plays from analysis CSV"""
        try:
            df: pd.DataFrame = pd.read_csv(csv_file)
            # Filter for strong edges only
            actionable: pd.DataFrame = df[
                (df['recommendation'] != 'PASS') &
                (df['confidence'] >= 10.0) &
                (abs(df['edge_percent']) >= 8.0)
            ].copy()

            print(f"🎯 LOADED {len(actionable)} HIGH-CONFIDENCE PLAYS")
            return actionable.to_dict('records')

        except Exception as e:
            print(f"❌ Error loading plays: {e}")
            return []

    def calculate_correlation(self, play1, play2):
        """Calculate correlation between two plays"""
        # Same player = high correlation
        if play1['player'] == play2['player']:
            return self.correlation_matrix.get('same_player', 0.95)

        # Same game/team correlation
        if play1.get('team') == play2.get('team'):
            return 0.4

        # Prop type correlation
        prop1 = play1['prop_type'].lower()
        prop2 = play2['prop_type'].lower()

        corr_key = tuple(sorted([prop1, prop2]))
        return self.correlation_matrix.get(corr_key, 0.1)

    def calculate_parlay_ev(self, plays):
        """Calculate expected value with correlation adjustments"""
        if len(plays) < 2:
            return 0

        # Base EV calculation
        total_edge = sum(abs(play['edge_percent']) for play in plays)
        avg_confidence = sum(play['confidence'] for play in plays) / len(plays)

        # Correlation penalty
        correlation_penalty = 0
        for i, play1 in enumerate(plays):
            for play2 in plays[i+1:]:
                corr = self.calculate_correlation(play1, play2)
                correlation_penalty += corr * self.max_correlation_penalty

        # Adjusted EV
        adjusted_ev = total_edge - correlation_penalty
        parlay_confidence = avg_confidence * (0.8 ** (len(plays) - 1))  # Decay

        return {
            'raw_ev': total_edge,
            'correlation_penalty': correlation_penalty,
            'adjusted_ev': adjusted_ev,
            'confidence': parlay_confidence,
            'size': len(plays)
        }

    def build_optimal_parlays(self, plays, max_parlays=20):
        """Build optimal parlays using correlation analysis"""
        if len(plays) < 2:
            print("❌ Need at least 2 plays for parlays")
            return []

        print(f"🧠 BUILDING PARLAYS FROM {len(plays)} PLAYS...")

        all_parlays = []

        # Generate all possible combinations
        for size in range(self.min_parlay_size, min(self.max_parlay_size + 1, len(plays) + 1)):
            for combo in combinations(plays, size):
                parlay_stats = self.calculate_parlay_ev(list(combo))

                if parlay_stats['adjusted_ev'] >= self.min_combined_edge:
                    all_parlays.append({
                        'plays': list(combo),
                        'stats': parlay_stats
                    })

        # Sort by adjusted EV
        all_parlays.sort(key=lambda x: x['stats']['adjusted_ev'], reverse=True)

        print(f"✅ BUILT {len(all_parlays)} VIABLE PARLAYS")
        return all_parlays[:max_parlays]

    def display_top_parlays(self, parlays, top_n=10):
        """Display top parlays with details"""
        if not parlays:
            print("❌ No viable parlays found")
            return

        print(f"\n🏆 TOP {min(top_n, len(parlays))} PARLAYS:")
        print("=" * 100)

        for i, parlay in enumerate(parlays[:top_n], 1):
            stats = parlay['stats']
            plays = parlay['plays']

            print(f"\n#{i} PARLAY - {stats['size']} LEG{'S' if stats['size'] > 1 else ''}")
            print(f"💰 EV: {stats['adjusted_ev']:.1f}% | Confidence: {stats['confidence']:.1f}%")
            print(f"📊 Raw EV: {stats['raw_ev']:.1f}% | Correlation Penalty: -{stats['correlation_penalty']:.1f}%")
            print("-" * 80)

            for j, play in enumerate(plays, 1):
                rec = play['recommendation']
                edge = play['edge_percent']
                conf = play['confidence']
                print(f"  {j}. {play['player'][:20]:<20} {play['prop_type'][:12]:<12} {play['line']:>5.1f} {rec:<6} ({edge:+5.1f}%, {conf:.0f}%)")

            print("-" * 80)

    def save_parlays(self, parlays, filename=None):
        """Save parlays to JSON file"""
        if not parlays:
            return None

        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"optimal_parlays_{timestamp}.json"

        # Convert to serializable format
        serializable_parlays = []
        for parlay in parlays:
            serializable_parlays.append({
                'plays': parlay['plays'],
                'stats': parlay['stats'],
                'timestamp': datetime.now().isoformat()
            })

        with open(filename, 'w') as f:
            json.dump(serializable_parlays, f, indent=2)

        print(f"💾 SAVED {len(parlays)} parlays to {filename}")
        return filename

def main():
    """Run advanced parlay builder"""
    builder = AdvancedParlayBuilder()

    # Load latest analysis
    analysis_file = "live_analysis_20250929_100724.csv"
    plays = builder.load_actionable_plays(analysis_file)

    if not plays:
        print("❌ No actionable plays found")
        return

    # Build optimal parlays
    parlays = builder.build_optimal_parlays(plays, max_parlays=50)

    if parlays:
        # Display top parlays
        builder.display_top_parlays(parlays, top_n=15)

        # Save results
        filename = builder.save_parlays(parlays)

        print(f"\n🎉 PARLAY ANALYSIS COMPLETE")
        print(f"📈 {len(parlays)} optimal parlays generated")
        print(f"💾 Results saved to: {filename}")

        # Quick stats
        avg_ev = sum(p['stats']['adjusted_ev'] for p in parlays) / len(parlays)
        avg_size = sum(p['stats']['size'] for p in parlays) / len(parlays)
        print(f"📊 Average EV: {avg_ev:.1f}%")
        print(f"🎯 Average Size: {avg_size:.1f} legs")

    else:
        print("❌ No viable parlays found with current criteria")

if __name__ == "__main__":
    main()
