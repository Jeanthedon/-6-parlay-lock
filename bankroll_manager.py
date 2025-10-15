#!/usr/bin/env python3
"""
PROFESSIONAL BANKROLL MANAGER
Kelly Criterion + Risk Management for Live Betting
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json
import math

class BankrollManager:
    def __init__(self, starting_bankroll=1000):
        self.starting_bankroll = starting_bankroll
        self.current_bankroll = starting_bankroll
        self.max_bet_percentage = 0.05  # Max 5% per bet
        self.min_bet_amount = 10  # Minimum bet
        self.max_bet_amount = 200  # Maximum bet
        self.min_edge_for_bet = 8.0  # Minimum 8% edge
        
        # Risk categories
        self.risk_multipliers = {
            'conservative': 0.5,
            'moderate': 1.0,
            'aggressive': 1.5
        }
        
        self.bet_history = []
        
    def calculate_kelly_fraction(self, edge_percent, confidence):
        """Calculate Kelly Criterion bet sizing"""
        # Convert edge percentage to decimal
        edge = edge_percent / 100.0
        
        # Estimate implied probability from confidence
        win_rate = min(confidence / 100.0, 0.95)  # Cap at 95%
        
        # Kelly formula: f = (bp - q) / b
        # Where b = odds - 1, p = win probability, q = 1 - p
        # For positive edge: f = edge / (1 + edge)
        if edge <= 0:
            return 0
        
        # Conservative Kelly (fractional)
        kelly_fraction = edge / (1 + edge) * (win_rate / 0.6)  # Adjusted for confidence
        
        # Apply maximum bet limit
        kelly_fraction = min(kelly_fraction, self.max_bet_percentage)
        
        return kelly_fraction
    
    def calculate_bet_size(self, play, risk_level='moderate'):
        """Calculate optimal bet size for a play"""
        edge = abs(play['edge_percent'])
        confidence = play['confidence']
        
        # Must meet minimum edge requirement
        if edge < self.min_edge_for_bet:
            return 0
        
        # Calculate Kelly fraction
        kelly_fraction = self.calculate_kelly_fraction(edge, confidence)
        
        # Apply risk multiplier
        risk_multiplier = self.risk_multipliers.get(risk_level, 1.0)
        adjusted_fraction = kelly_fraction * risk_multiplier
        
        # Calculate bet amount
        bet_amount = self.current_bankroll * adjusted_fraction
        
        # Apply min/max limits
        bet_amount = max(bet_amount, self.min_bet_amount)
        bet_amount = min(bet_amount, self.max_bet_amount)
        bet_amount = min(bet_amount, self.current_bankroll * self.max_bet_percentage)
        
        return round(bet_amount, 2)
    
    def calculate_parlay_bet_size(self, parlay, risk_level='conservative'):
        """Calculate bet size for parlays (more conservative)"""
        stats = parlay['stats']
        
        # Parlays are riskier - use conservative approach
        adjusted_ev = stats['adjusted_ev']
        confidence = stats['confidence']
        
        if adjusted_ev < 15.0:  # Higher threshold for parlays
            return 0
        
        # More conservative Kelly for parlays
        edge = adjusted_ev / 100.0
        kelly_fraction = edge / (2 + edge) * 0.5  # More conservative
        
        # Apply risk multiplier (default conservative for parlays)
        risk_multiplier = self.risk_multipliers.get(risk_level, 0.5)
        adjusted_fraction = kelly_fraction * risk_multiplier
        
        # Calculate bet amount
        bet_amount = self.current_bankroll * adjusted_fraction
        
        # Stricter limits for parlays
        max_parlay_bet = self.current_bankroll * 0.02  # Max 2% on parlays
        bet_amount = max(bet_amount, self.min_bet_amount)
        bet_amount = min(bet_amount, max_parlay_bet)
        
        return round(bet_amount, 2)
    
    def create_betting_recommendations(self, plays, parlays=None, risk_level='moderate'):
        """Create complete betting recommendations with bankroll management"""
        recommendations = []
        total_allocated = 0
        
        print(f"💰 BANKROLL MANAGEMENT ANALYSIS")
        print(f"📊 Current Bankroll: ${self.current_bankroll:,.2f}")
        print(f"🎯 Risk Level: {risk_level.upper()}")
        print("=" * 80)
        
        # Single play recommendations
        print(f"\n🎲 SINGLE PLAY RECOMMENDATIONS:")
        for i, play in enumerate(plays[:20], 1):  # Top 20 plays
            bet_size = self.calculate_bet_size(play, risk_level)
            
            if bet_size > 0:
                total_allocated += bet_size
                percentage = (bet_size / self.current_bankroll) * 100
                
                recommendations.append({
                    'type': 'single',
                    'play': play,
                    'bet_size': bet_size,
                    'percentage': percentage
                })
                
                print(f"{i:2d}. ${bet_size:6.2f} ({percentage:4.1f}%) - {play['player'][:20]} {play['prop_type']} {play['recommendation']} ({play['edge_percent']:+.1f}%)")
        
        # Parlay recommendations
        if parlays:
            print(f"\n🎰 PARLAY RECOMMENDATIONS:")
            for i, parlay in enumerate(parlays[:10], 1):  # Top 10 parlays
                bet_size = self.calculate_parlay_bet_size(parlay, 'conservative')
                
                if bet_size > 0:
                    total_allocated += bet_size
                    percentage = (bet_size / self.current_bankroll) * 100
                    
                    recommendations.append({
                        'type': 'parlay',
                        'parlay': parlay,
                        'bet_size': bet_size,
                        'percentage': percentage
                    })
                    
                    stats = parlay['stats']
                    print(f"{i:2d}. ${bet_size:6.2f} ({percentage:4.1f}%) - {stats['size']}-leg parlay ({stats['adjusted_ev']:+.1f}% EV)")
        
        # Summary
        total_percentage = (total_allocated / self.current_bankroll) * 100
        remaining_bankroll = self.current_bankroll - total_allocated
        
        print(f"\n📈 ALLOCATION SUMMARY:")
        print(f"💸 Total Allocated: ${total_allocated:,.2f} ({total_percentage:.1f}%)")
        print(f"💰 Remaining Bankroll: ${remaining_bankroll:,.2f}")
        print(f"🎯 Number of Bets: {len(recommendations)}")
        
        if total_percentage > 20:
            print("⚠️  WARNING: High allocation percentage - consider reducing bet sizes")
        
        return recommendations
    
    def save_recommendations(self, recommendations, filename=None):
        """Save betting recommendations to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"betting_recommendations_{timestamp}.json"
        
        # Add metadata
        output = {
            'timestamp': datetime.now().isoformat(),
            'current_bankroll': self.current_bankroll,
            'total_recommendations': len(recommendations),
            'total_allocated': sum(r['bet_size'] for r in recommendations),
            'recommendations': recommendations
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2, default=str)
        
        print(f"💾 RECOMMENDATIONS SAVED: {filename}")
        return filename

def main():
    """Run bankroll management analysis"""
    # Initialize with example bankroll
    manager = BankrollManager(starting_bankroll=2000)
    
    # Load analysis data
    try:
        df = pd.read_csv("live_analysis_20250929_100724.csv")
        actionable_plays = df[
            (df['recommendation'] != 'PASS') & 
            (df['confidence'] >= 12.0) &
            (abs(df['edge_percent']) >= 10.0)  # Higher threshold
        ].to_dict('records')
        
        print(f"🎯 LOADED {len(actionable_plays)} HIGH-QUALITY PLAYS")
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return
    
    # Load parlays if available
    parlays = None
    try:
        # This would load from parlay builder output
        print("📊 Parlay data not available - focusing on single plays")
    except:
        pass
    
    # Create recommendations for different risk levels
    for risk_level in ['conservative', 'moderate', 'aggressive']:
        print(f"\n{'='*100}")
        print(f"🎯 {risk_level.upper()} RISK PROFILE")
        print(f"{'='*100}")
        
        recommendations = manager.create_betting_recommendations(
            actionable_plays, parlays, risk_level
        )
        
        # Save recommendations
        filename = manager.save_recommendations(recommendations)

if __name__ == "__main__":
    main()
