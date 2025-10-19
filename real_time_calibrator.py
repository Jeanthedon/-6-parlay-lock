#!/usr/bin/env python3
"""
Real-Time Confidence Calibration System
Tracks actual bet outcomes and dynamically adjusts confidence scores.

Philosophy:
- Start with odds-implied confidence (60-67% from sportsbooks)
- Track real outcomes via talk_to_system.py
- Build historical accuracy database
- Adjust future confidence scores based on what actually hits

Database Schema:
{
    "player_market_history": {
        "Player Name|Market Type": {
            "total_bets": int,
            "hits": int,
            "hit_rate": float,
            "confidence_adjustment": float,
            "last_updated": str
        }
    },
    "market_type_history": {
        "Passing Yards": {
            "total_bets": int,
            "hits": int,
            "hit_rate": float,
            "multiplier": float
        }
    },
    "global_stats": {
        "total_parlays": int,
        "won_parlays": int,
        "total_legs": int,
        "hit_legs": int,
        "overall_hit_rate": float
    }
}
"""

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, Optional

import pandas as pd


class RealTimeCalibrator:
    """Real-time confidence calibration based on actual outcomes"""
    
    def __init__(self, history_file: str = 'data/confidence_history.json'):
        self.history_file = history_file
        self.history = self._load_history()
        
        # Calibration parameters
        self.min_sample_size = 10  # Minimum bets before adjusting
        self.max_adjustment = 10.0  # Max +/- adjustment in percentage points
        self.learning_rate = 0.3  # How quickly to adapt (0-1)
        
    def _load_history(self) -> Dict[str, Any]:
        """Load historical outcomes from JSON file"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading history: {e}")
        
        # Initialize empty history
        return {
            'player_market_history': {},
            'market_type_history': {},
            'global_stats': {
                'total_parlays': 0,
                'won_parlays': 0,
                'total_legs': 0,
                'hit_legs': 0,
                'overall_hit_rate': 0.0
            },
            'last_updated': datetime.now(timezone.utc).isoformat()
        }
    
    def _save_history(self) -> None:
        """Save history to JSON file"""
        self.history['last_updated'] = datetime.now(timezone.utc).isoformat()
        os.makedirs(os.path.dirname(self.history_file), exist_ok=True)
        with open(self.history_file, 'w') as f:
            json.dump(self.history, f, indent=2)
    
    def record_outcome(self, player: str, market: str, predicted_conf: float, 
                      did_hit: bool) -> None:
        """
        Record the outcome of a single prop bet
        
        Args:
            player: Player name
            market: Market type (e.g., "Passing Yards", "Receptions")
            predicted_conf: The confidence we predicted (60-100)
            did_hit: True if bet won, False if lost
        """
        # Update player-market history
        key = f"{player}|{market}"
        if key not in self.history['player_market_history']:
            self.history['player_market_history'][key] = {
                'total_bets': 0,
                'hits': 0,
                'hit_rate': 0.0,
                'confidence_adjustment': 0.0,
                'last_updated': ''
            }
        
        pm_hist = self.history['player_market_history'][key]
        pm_hist['total_bets'] += 1
        pm_hist['hits'] += 1 if did_hit else 0
        pm_hist['hit_rate'] = pm_hist['hits'] / pm_hist['total_bets'] * 100
        pm_hist['last_updated'] = datetime.now(timezone.utc).isoformat()
        
        # Calculate adjustment (only if enough samples)
        if pm_hist['total_bets'] >= self.min_sample_size:
            actual_rate = pm_hist['hit_rate']
            # If we predicted 65% but they hit 75%, boost by (75-65) * learning_rate
            raw_adjustment = (actual_rate - predicted_conf) * self.learning_rate
            pm_hist['confidence_adjustment'] = max(-self.max_adjustment, 
                                                   min(self.max_adjustment, raw_adjustment))
        
        # Update market type history
        if market not in self.history['market_type_history']:
            self.history['market_type_history'][market] = {
                'total_bets': 0,
                'hits': 0,
                'hit_rate': 0.0,
                'multiplier': 1.0
            }
        
        m_hist = self.history['market_type_history'][market]
        m_hist['total_bets'] += 1
        m_hist['hits'] += 1 if did_hit else 0
        m_hist['hit_rate'] = m_hist['hits'] / m_hist['total_bets'] * 100
        
        # Calculate multiplier (e.g., if market hits 70% when expected 60%, multiplier = 1.17)
        if m_hist['total_bets'] >= self.min_sample_size:
            expected_rate = 60.0  # Baseline (typical sportsbook odds)
            m_hist['multiplier'] = m_hist['hit_rate'] / expected_rate
        
        # Update global stats
        self.history['global_stats']['total_legs'] += 1
        self.history['global_stats']['hit_legs'] += 1 if did_hit else 0
        self.history['global_stats']['overall_hit_rate'] = (
            self.history['global_stats']['hit_legs'] / 
            self.history['global_stats']['total_legs'] * 100
        )
        
        self._save_history()
    
    def record_parlay_outcome(self, parlay_name: str, legs: list, did_win: bool) -> None:
        """
        Record the outcome of a full parlay
        
        Args:
            parlay_name: Name of the parlay (e.g., "THE CRUSHER")
            legs: List of dicts with keys: player, market, confidence, hit
            did_win: True if parlay won, False if lost
        """
        # Update global parlay stats
        self.history['global_stats']['total_parlays'] += 1
        self.history['global_stats']['won_parlays'] += 1 if did_win else 0
        
        # Record each leg
        for leg in legs:
            player = leg.get('player', '')
            market = leg.get('market', '')
            confidence = leg.get('confidence', 60.0)
            hit = leg.get('hit', False)
            
            if player and market:
                self.record_outcome(player, market, confidence, hit)
        
        print(f"✅ Recorded parlay outcome: {parlay_name} ({'WON' if did_win else 'LOST'})")
    
    def get_adjusted_confidence(self, player: str, market: str, 
                                base_confidence: float) -> float:
        """
        Get calibrated confidence for a prop
        
        Args:
            player: Player name
            market: Market type
            base_confidence: Initial confidence from odds (60-67%)
        
        Returns:
            Adjusted confidence based on historical performance
        """
        adjusted = base_confidence
        
        # Apply player-market specific adjustment
        key = f"{player}|{market}"
        if key in self.history['player_market_history']:
            pm_hist = self.history['player_market_history'][key]
            if pm_hist['total_bets'] >= self.min_sample_size:
                adjusted += pm_hist['confidence_adjustment']
        
        # Apply market type multiplier
        if market in self.history['market_type_history']:
            m_hist = self.history['market_type_history'][market]
            if m_hist['total_bets'] >= self.min_sample_size:
                adjusted *= m_hist['multiplier']
        
        # Clamp to reasonable range (50-95%)
        adjusted = max(50.0, min(95.0, adjusted))
        
        return adjusted
    
    def apply_to_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply real-time calibration to a dataframe of props
        
        Expects columns: player, market, confidence
        Adds column: calibrated_confidence
        """
        df = df.copy()
        
        def calibrate_row(row):
            return self.get_adjusted_confidence(
                row['player'], 
                row['market'], 
                row['confidence']
            )
        
        df['calibrated_confidence'] = df.apply(calibrate_row, axis=1)
        
        return df
    
    def get_statistics_report(self) -> str:
        """Generate human-readable statistics report"""
        stats = self.history['global_stats']
        
        report = "\n" + "=" * 60 + "\n"
        report += "📊 REAL-TIME CALIBRATION STATISTICS\n"
        report += "=" * 60 + "\n"
        
        report += f"\n🎯 Overall Performance:\n"
        report += f"   Total Parlays: {stats['total_parlays']}\n"
        report += f"   Won Parlays: {stats['won_parlays']}\n"
        if stats['total_parlays'] > 0:
            win_rate = stats['won_parlays'] / stats['total_parlays'] * 100
            report += f"   Win Rate: {win_rate:.1f}%\n"
        
        report += f"\n📈 Individual Legs:\n"
        report += f"   Total Legs: {stats['total_legs']}\n"
        report += f"   Hit Legs: {stats['hit_legs']}\n"
        report += f"   Overall Hit Rate: {stats['overall_hit_rate']:.1f}%\n"
        
        # Top performing markets
        market_hist = self.history['market_type_history']
        if market_hist:
            sorted_markets = sorted(
                market_hist.items(), 
                key=lambda x: x[1]['hit_rate'], 
                reverse=True
            )[:5]
            
            report += f"\n🔥 Top 5 Markets (by hit rate):\n"
            for market, data in sorted_markets:
                if data['total_bets'] >= self.min_sample_size:
                    report += f"   {market}: {data['hit_rate']:.1f}% ({data['total_bets']} bets)\n"
        
        # Players with best adjustments
        player_hist = self.history['player_market_history']
        if player_hist:
            qualified = [(k, v) for k, v in player_hist.items() 
                        if v['total_bets'] >= self.min_sample_size]
            sorted_players = sorted(
                qualified, 
                key=lambda x: x[1]['hit_rate'], 
                reverse=True
            )[:5]
            
            if sorted_players:
                report += f"\n⭐ Top 5 Player-Market Combos:\n"
                for key, data in sorted_players:
                    player, market = key.split('|')
                    adj = data['confidence_adjustment']
                    adj_str = f"+{adj:.1f}" if adj > 0 else f"{adj:.1f}"
                    report += f"   {player} - {market}: {data['hit_rate']:.1f}% " \
                             f"({data['total_bets']} bets, {adj_str}% adjustment)\n"
        
        report += "\n" + "=" * 60 + "\n"
        
        return report


# Integration function for talk_to_system.py
def integrate_with_talk_system():
    """
    Example integration with talk_to_system.py
    
    Add this to talk_to_system.py after logging wins/losses:
    
    from real_time_calibrator import RealTimeCalibrator
    
    calibrator = RealTimeCalibrator()
    
    # After user logs a win/loss:
    calibrator.record_parlay_outcome(
        parlay_name="THE CRUSHER",
        legs=[
            {'player': 'Josh Jacobs', 'market': 'Rushing Yards', 'confidence': 65.0, 'hit': True},
            {'player': 'Romeo Doubs', 'market': 'Receiving Yards', 'confidence': 68.0, 'hit': True},
            ...
        ],
        did_win=True
    )
    """
    pass


# Standalone testing
if __name__ == '__main__':
    calibrator = RealTimeCalibrator()
    
    print("Testing Real-Time Calibrator...")
    print()
    
    # Simulate some outcomes
    print("Simulating 20 prop outcomes...")
    test_props = [
        ('Josh Jacobs', 'Rushing Yards', 65.0, True),
        ('Josh Jacobs', 'Rushing Yards', 65.0, True),
        ('Josh Jacobs', 'Rushing Yards', 65.0, False),
        ('Patrick Mahomes', 'Passing Yards', 62.0, True),
        ('Patrick Mahomes', 'Passing Yards', 62.0, True),
        ('Patrick Mahomes', 'Passing Yards', 62.0, True),
        ('Travis Kelce', 'Receptions', 67.0, True),
        ('Travis Kelce', 'Receptions', 67.0, True),
        ('Travis Kelce', 'Receptions', 67.0, True),
        ('Travis Kelce', 'Receptions', 67.0, True),
        ('Christian McCaffrey', 'Rushing Yards', 64.0, False),
        ('Christian McCaffrey', 'Rushing Yards', 64.0, False),
        ('Christian McCaffrey', 'Rushing Yards', 64.0, False),
        ('Tyreek Hill', 'Receiving Yards', 66.0, True),
        ('Tyreek Hill', 'Receiving Yards', 66.0, True),
        ('Tyreek Hill', 'Receiving Yards', 66.0, False),
        ('Davante Adams', 'Receptions', 68.0, True),
        ('Davante Adams', 'Receptions', 68.0, True),
        ('Davante Adams', 'Receptions', 68.0, True),
        ('Davante Adams', 'Receptions', 68.0, True),
    ]
    
    for player, market, conf, hit in test_props:
        calibrator.record_outcome(player, market, conf, hit)
    
    print("✅ Recorded 20 outcomes")
    print()
    
    # Show statistics
    print(calibrator.get_statistics_report())
    
    # Test adjustments
    print("\n🔧 Testing Confidence Adjustments:")
    print(f"   Josh Jacobs Rushing Yards (base 65.0%): "
          f"{calibrator.get_adjusted_confidence('Josh Jacobs', 'Rushing Yards', 65.0):.1f}%")
    print(f"   Patrick Mahomes Passing Yards (base 62.0%): "
          f"{calibrator.get_adjusted_confidence('Patrick Mahomes', 'Passing Yards', 62.0):.1f}%")
    print(f"   Travis Kelce Receptions (base 67.0%): "
          f"{calibrator.get_adjusted_confidence('Travis Kelce', 'Receptions', 67.0):.1f}%")
    print(f"   Christian McCaffrey Rushing Yards (base 64.0%): "
          f"{calibrator.get_adjusted_confidence('Christian McCaffrey', 'Rushing Yards', 64.0):.1f}%")
    
    print(f"\n📁 History saved to: {calibrator.history_file}")
