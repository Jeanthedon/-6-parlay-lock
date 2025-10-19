#!/usr/bin/env python3
"""
WEEKLY EVOLUTION CYCLE
======================
Automate the Monday-Friday improvement loop.
Learn from results. Refine your edge. Compound your advantage.
"""

import os
import json
import subprocess
from datetime import datetime, timedelta
from typing import Dict, List, Any

class WeeklyEvolutionCycle:
    """Automate the weekly learning and refinement process"""
    
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(self.base_dir, 'data')
        self.override_dir = os.path.join(self.data_dir, 'override')
        self.results_dir = os.path.join(self.base_dir, 'deployment_results')
        
    def monday_analyze(self):
        """Monday: Analyze weekend results"""
        print("\n" + "="*70)
        print("📊 MONDAY: ANALYZE WEEKEND RESULTS")
        print("="*70)
        
        # Step 1: Run confidence calibrator
        print("\n1️⃣ Recalibrating confidence based on actual results...")
        self._run_command("python3 confidence_calibrator.py")
        
        # Step 2: Check bankroll
        print("\n2️⃣ Checking bankroll status...")
        self._show_bankroll()
        
        # Step 3: Analyze what worked
        print("\n3️⃣ Analyzing winning patterns...")
        self._analyze_winners()
        
        # Step 4: Analyze what failed
        print("\n4️⃣ Analyzing losing patterns...")
        self._analyze_losers()
        
        print("\n✅ Monday analysis complete")
        print("   📝 ACTION: Review trust lists and variance settings")
    
    def tuesday_refine(self):
        """Tuesday: Refine your edge"""
        print("\n" + "="*70)
        print("🔧 TUESDAY: REFINE YOUR EDGE")
        print("="*70)
        
        # Step 1: Review override engine performance
        print("\n1️⃣ Reviewing override engine performance...")
        self._check_override_performance()
        
        # Step 2: Update trust lists
        print("\n2️⃣ Trust list recommendations...")
        self._suggest_trust_updates()
        
        # Step 3: Update variance settings
        print("\n3️⃣ Variance adjustment recommendations...")
        self._suggest_variance_updates()
        
        # Step 4: Review prop types
        print("\n4️⃣ Prop type performance...")
        self._analyze_prop_types()
        
        print("\n✅ Tuesday refinement complete")
        print("   📝 ACTION: Implement recommended changes")
    
    def wednesday_prep(self):
        """Wednesday-Thursday: Data prep"""
        print("\n" + "="*70)
        print("🎯 WEDNESDAY: DATA PREPARATION")
        print("="*70)
        
        # Step 1: Validate data integrity
        print("\n1️⃣ Running data integrity checks...")
        self._run_command("python3 data_integrity_nfl.py")
        
        # Step 2: Run mandatory checks
        print("\n2️⃣ Running mandatory checks integration...")
        self._run_command("python3 mandatory_checks_integration.py")
        
        # Step 3: Update prop data
        print("\n3️⃣ Checking for updated prop data...")
        self._check_prop_data()
        
        print("\n✅ Wednesday prep complete")
        print("   📝 ACTION: Ensure clean data for Friday generation")
    
    def friday_generate(self):
        """Friday: Generate picks with CONVICTION"""
        print("\n" + "="*70)
        print("🎯 FRIDAY: GENERATE WITH CONVICTION")
        print("="*70)
        
        # Step 1: Run pre-bet checklist
        print("\n1️⃣ Running pre-bet checklist...")
        self._run_command("python3 pre_bet_checklist.py")
        
        # Step 2: Generate parlays
        print("\n2️⃣ Generating parlays with live data...")
        self._run_command("python3 optimized_6_parlay_system.py --use-live-data")
        
        # Step 3: Enforce conviction
        print("\n3️⃣ Enforcing conviction betting...")
        self._run_command("python3 the_best.py")
        
        # Step 4: Review output
        print("\n4️⃣ Reviewing generated parlays...")
        self._show_latest_results()
        
        print("\n✅ Friday generation complete")
        print("   📝 ACTION: Review betting sheet and place bets")
    
    def _run_command(self, command: str):
        """Run a system command and show output"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                timeout=300
            )
            if result.returncode == 0:
                print(f"   ✅ {command}")
                if result.stdout:
                    print(result.stdout[:500])  # First 500 chars
            else:
                print(f"   ❌ {command} failed")
                if result.stderr:
                    print(result.stderr[:500])
        except FileNotFoundError:
            print(f"   ⚠️ {command} - File not found")
        except subprocess.TimeoutExpired:
            print(f"   ⚠️ {command} - Timeout")
        except Exception as e:
            print(f"   ⚠️ {command} - Error: {e}")
    
    def _show_bankroll(self):
        """Display current bankroll status"""
        bankroll_file = os.path.join(self.data_dir, 'bankroll.json')
        if os.path.exists(bankroll_file):
            with open(bankroll_file, 'r') as f:
                data = json.load(f)
                print(f"   💰 Current: ${data.get('current_bankroll', 0):.2f}")
                print(f"   📈 Wins: {data.get('total_wins', 0)}")
                print(f"   📉 Losses: {data.get('total_losses', 0)}")
                win_rate = data.get('total_wins', 0) / max(data.get('total_wins', 0) + data.get('total_losses', 0), 1)
                print(f"   🎯 Win Rate: {win_rate*100:.1f}%")
        else:
            print("   ⚠️ No bankroll data found")
    
    def _analyze_winners(self):
        """Analyze winning patterns"""
        history_file = os.path.join(self.data_dir, 'parlay_learning_history.json')
        if os.path.exists(history_file):
            with open(history_file, 'r') as f:
                data = json.load(f)
                # Find wins from last 7 days
                cutoff = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
                print(f"   📅 Analyzing wins since {cutoff}")
                print("   💡 Look for common traits in winning parlays")
        else:
            print("   ⚠️ No history data found")
    
    def _analyze_losers(self):
        """Analyze losing patterns"""
        print("   🔍 Common loss patterns to watch:")
        print("      • Too many legs (6+ leg parlays)")
        print("      • Correlation traps (same team multiple props)")
        print("      • Low conviction (sub-70% plays)")
        print("      • Ignored RED flags from override engine")
    
    def _check_override_performance(self):
        """Check if override engine is actually helping"""
        print("   📊 Override Engine Performance Metrics:")
        print("      • GREEN flag hit rate: Track manually")
        print("      • YELLOW flag hit rate: Track manually")
        print("      • RED flag avoided losses: Track manually")
        print("   💡 If GREEN doesn't hit 5%+ more than YELLOW, recalibrate")
    
    def _suggest_trust_updates(self):
        """Suggest trust list updates"""
        trust_file = os.path.join(self.override_dir, 'trust_list.json')
        if os.path.exists(trust_file):
            print(f"   📄 Trust list: {trust_file}")
            print("   💡 Review: Who delivered? Who disappointed?")
            print("   ✅ Add consistent performers")
            print("   ❌ Remove unreliable players")
        else:
            print("   ⚠️ Trust list not found")
    
    def _suggest_variance_updates(self):
        """Suggest variance setting updates"""
        variance_file = os.path.join(self.override_dir, 'prop_variance.json')
        if os.path.exists(variance_file):
            print(f"   📄 Variance settings: {variance_file}")
            print("   💡 Review: Which markets are too volatile?")
            print("   ⚠️ Increase variance for unpredictable props")
        else:
            print("   ⚠️ Variance settings not found")
    
    def _analyze_prop_types(self):
        """Analyze prop type performance"""
        print("   📊 Prop Type Analysis:")
        print("      • Receptions: Generally reliable")
        print("      • Rushing yards: High variance")
        print("      • Passing yards: Weather dependent")
        print("      • TDs: Very volatile (avoid)")
        print("   💡 Focus on props with consistent hit rates")
    
    def _check_prop_data(self):
        """Check prop data freshness"""
        prop_file = os.path.join(self.data_dir, 'nfl_props.csv')
        if os.path.exists(prop_file):
            mod_time = os.path.getmtime(prop_file)
            age_days = (datetime.now().timestamp() - mod_time) / 86400
            print(f"   📄 Props data age: {age_days:.1f} days")
            if age_days > 3:
                print("   ⚠️ Prop data may be stale - update recommended")
            else:
                print("   ✅ Prop data is fresh")
        else:
            print("   ❌ No prop data found")
    
    def _show_latest_results(self):
        """Show latest parlay generation results"""
        if os.path.exists(self.results_dir):
            files = sorted([f for f in os.listdir(self.results_dir) if f.startswith('summary_report_')])
            if files:
                latest = files[-1]
                print(f"   📄 Latest: {latest}")
                with open(os.path.join(self.results_dir, latest), 'r') as f:
                    content = f.read()
                    print(content[:800])  # First 800 chars
            else:
                print("   ⚠️ No results found")
        else:
            print("   ⚠️ Results directory not found")
    
    def run_full_cycle(self):
        """Run appropriate task based on day of week"""
        day = datetime.now().strftime('%A')
        
        print(f"\n🗓️ Today is {day}")
        
        if day == 'Monday':
            self.monday_analyze()
        elif day == 'Tuesday':
            self.tuesday_refine()
        elif day in ['Wednesday', 'Thursday']:
            self.wednesday_prep()
        elif day == 'Friday':
            self.friday_generate()
        else:
            print(f"   No scheduled tasks for {day}")
            print("   Enjoy your weekend! 🎉")


def main():
    print("""
    ╔══════════════════════════════════════════════════════════════════╗
    ║                                                                  ║
    ║               WEEKLY EVOLUTION CYCLE                             ║
    ║                                                                  ║
    ║    Monday:    Analyze results, recalibrate confidence           ║
    ║    Tuesday:   Refine edge, update trust/variance                ║
    ║    Wed-Thu:   Data prep, integrity checks                       ║
    ║    Friday:    Generate with conviction                          ║
    ║                                                                  ║
    ║    "The best isn't built in a day. It's built daily."           ║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)
    
    cycle = WeeklyEvolutionCycle()
    cycle.run_full_cycle()


if __name__ == '__main__':
    main()
