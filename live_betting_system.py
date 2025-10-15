#!/usr/bin/env python3
"""
LIVE BETTING SYSTEM - Complete Pipeline
Real PrizePicks data → Edge detection → Betting recommendations
NO MOCKS, ONLY LIVE DATA
"""

from live_data_collector import LiveDataCollector
from live_projection_engine import LiveProjectionEngine
import pandas as pd
from datetime import datetime
import json

class LiveBettingSystem:
    def __init__(self):
        self.collector = LiveDataCollector()
        self.engine = LiveProjectionEngine()
        
    def run_complete_analysis(self, sport='MLB'):
        """Run complete live betting analysis pipeline"""
        print("=" * 60)
        print("🚀 LIVE BETTING SYSTEM STARTING")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Step 1: Collect live props
        print("\n📡 STEP 1: COLLECTING LIVE PROPS")
        props = self.collector.get_live_props(sport)
        
        if not props:
            print("❌ No live props collected - system stopped")
            return None
        
        # Save raw props
        props_file = self.collector.save_props_csv(props)
        
        # Step 2: Analyze for edges
        print("\n🧠 STEP 2: ANALYZING FOR BETTING EDGES")
        results, actionable = self.engine.analyze_props_batch(props)
        
        if not results:
            print("❌ No analysis results - system stopped")
            return None
            
        # Save analysis
        analysis_file = self.engine.save_analysis(results)
        
        # Step 3: Display recommendations
        print("\n💰 STEP 3: BETTING RECOMMENDATIONS")
        self.display_recommendations(actionable)
        
        # Step 4: Summary stats
        print("\n📊 STEP 4: SYSTEM SUMMARY")
        self.display_summary(props, results, actionable)
        
        return {
            'props_collected': len(props),
            'props_analyzed': len(results),
            'actionable_plays': len(actionable),
            'props_file': props_file,
            'analysis_file': analysis_file,
            'actionable': actionable
        }
    
    def display_recommendations(self, actionable):
        """Display betting recommendations"""
        if not actionable:
            print("❌ No actionable plays found (no 8%+ edges)")
            return
            
        print(f"🎯 FOUND {len(actionable)} ACTIONABLE PLAYS:")
        print("-" * 80)
        print(f"{'#':<3} {'PLAYER':<20} {'PROP':<12} {'LINE':<6} {'REC':<6} {'EDGE':<8} {'CONF':<6}")
        print("-" * 80)
        
        for i, play in enumerate(actionable, 1):
            player = play['player'][:19]  # Truncate long names
            prop_type = play['prop_type'][:11]
            line = play['line']
            rec = play['recommendation']
            edge = f"{play['edge_percent']:+.1f}%"
            conf = f"{play['confidence']:.1f}%"
            
            print(f"{i:<3} {player:<20} {prop_type:<12} {line:<6.1f} {rec:<6} {edge:<8} {conf:<6}")
        
        print("-" * 80)
        print("🔥 THESE ARE LIVE REAL DATA PLAYS")
    
    def display_summary(self, props, results, actionable):
        """Display system summary statistics"""
        total_props = len(props)
        analyzed = len(results)
        actionable_count = len(actionable)
        
        hit_rate = (actionable_count / analyzed * 100) if analyzed > 0 else 0
        
        print(f"📈 PROPS COLLECTED: {total_props}")
        print(f"📊 PROPS ANALYZED: {analyzed}")
        print(f"🎯 ACTIONABLE PLAYS: {actionable_count}")
        print(f"⚡ HIT RATE: {hit_rate:.1f}%")
        
        if actionable_count > 0:
            avg_edge = sum(abs(play['edge_percent']) for play in actionable) / actionable_count
            avg_conf = sum(play['confidence'] for play in actionable) / actionable_count
            print(f"📊 AVG EDGE: {avg_edge:.1f}%")
            print(f"🎯 AVG CONFIDENCE: {avg_conf:.1f}%")
        
        print("\n✅ SYSTEM COMPLETE - ALL DATA IS LIVE/REAL")

def main():
    """Run the complete live betting system"""
    system = LiveBettingSystem()
    
    # Run analysis for MLB
    results = system.run_complete_analysis('MLB')
    
    if results:
        print(f"\n🎉 SUCCESS: System processed {results['props_collected']} live props")
        print(f"💾 Files saved: {results['props_file']}, {results['analysis_file']}")
        
        if results['actionable']:
            print(f"🚀 Ready to bet {len(results['actionable'])} plays!")
        else:
            print("⏳ No plays meet 8%+ edge threshold - wait for better opportunities")
    else:
        print("❌ System failed - check API connectivity")

if __name__ == "__main__":
    main()
