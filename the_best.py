#!/usr/bin/env python3
"""Integrated THE BEST betting orchestrator and conviction enforcement."""

from __future__ import annotations

import json
import math
import os
import subprocess
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:  # Optional dependency used for result logging
    from results_tracker import ResultsTracker
except ImportError:  # pragma: no cover - tracker may not be present yet
    ResultsTracker = None  # type: ignore

try:
    from confidence_override_engine import ConfidenceOverrideEngine
except ImportError:  # pragma: no cover - override engine optional
    ConfidenceOverrideEngine = None  # type: ignore

class ConvictionEnforcer:
    """Legacy conviction guard that enforces staking discipline."""
    
    def __init__(self):
        self.checklist_file = "data/the_best_daily_log.json"
        self.min_conviction_threshold = 70  # Don't bet below this
        self.elite_conviction_threshold = 85  # Your real edge
        self.max_parlays = 6  # Zero compromise
        
    def enforce_conviction_betting(self, parlays: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Force yourself to bet by conviction - block weak plays
        """
        print("\n" + "="*70)
        print("🎯 THE BEST - CONVICTION ENFORCEMENT")
        print("="*70)
        
        enforced_parlays: List[Dict[str, Any]] = []
        blocked_count = 0
        
        for parlay in parlays:
            combined_prob = parlay.get('combined_probability', 0)
            avg_confidence = parlay.get('average_confidence', 0)
            
            # Calculate true conviction (harmonic mean of probability)
            conviction_score = (combined_prob + avg_confidence) / 2
            
            if conviction_score < self.min_conviction_threshold:
                print(f"\n❌ BLOCKED: {parlay.get('parlay_name', 'Unknown')}")
                print(f"   Conviction: {conviction_score:.1f}% (Minimum: {self.min_conviction_threshold}%)")
                print(f"   REASON: Too weak - don't bet just for action")
                blocked_count += 1
            else:
                # Apply 80/20 staking
                original_stake = parlay.get('stake', 0)
                if conviction_score >= self.elite_conviction_threshold:
                    # Elite plays get 3x stake
                    parlay['stake'] = original_stake * 3
                    parlay['conviction_tier'] = 'ELITE'
                    print(f"\n✅ ELITE: {parlay.get('parlay_name', 'Unknown')}")
                    print(f"   Conviction: {conviction_score:.1f}%")
                    print(f"   Stake: ${original_stake:.2f} → ${parlay['stake']:.2f} (3x multiplier)")
                elif conviction_score >= 80:
                    # Strong plays get 2x stake
                    parlay['stake'] = original_stake * 2
                    parlay['conviction_tier'] = 'STRONG'
                    print(f"\n✅ STRONG: {parlay.get('parlay_name', 'Unknown')}")
                    print(f"   Conviction: {conviction_score:.1f}%")
                    print(f"   Stake: ${original_stake:.2f} → ${parlay['stake']:.2f} (2x multiplier)")
                else:
                    # Standard plays stay at 1x
                    parlay['conviction_tier'] = 'STANDARD'
                    print(f"\n⚪ STANDARD: {parlay.get('parlay_name', 'Unknown')}")
                    print(f"   Conviction: {conviction_score:.1f}%")
                    print(f"   Stake: ${original_stake:.2f} (1x)")
                
                enforced_parlays.append(parlay)
        
        print("\n" + "="*70)
        print(f"📊 ENFORCEMENT SUMMARY")
        print("="*70)
        print(f"Blocked (too weak): {blocked_count}")
        print(f"Approved: {len(enforced_parlays)}")
        print(f"Total reviewed: {len(parlays)}")
        
        if len(enforced_parlays) > self.max_parlays:
            print(f"\n⚠️ WARNING: {len(enforced_parlays)} parlays > {self.max_parlays} max")
            print("   Quality > Quantity. Consider tightening threshold.")
        
        return enforced_parlays
    
    def am_i_the_best_today(self, session_data: Dict[str, Any]) -> bool:
        """
        Daily discipline checklist - are you being THE BEST?
        """
        print("\n" + "="*70)
        print("🏆 AM I THE BEST TODAY?")
        print("="*70)
        
        checklist = {
            "Did I bet my 85%+ bigger than my 71%?": self._check_stake_alignment(session_data),
            "Did I skip all sub-70% plays?": self._check_minimum_threshold(session_data),
            "Did I avoid correlation traps?": self._check_correlation_safety(session_data),
            "Did I stop at 6 parlays?": self._check_parlay_limit(session_data),
            "Did I track every result?": self._check_result_tracking(session_data)
        }
        
        # Display results
        passed = 0
        failed = []
        
        for question, result in checklist.items():
            status = "✅" if result else "❌"
            print(f"{status} {question}")
            if result:
                passed += 1
            else:
                failed.append(question)
        
        print("\n" + "="*70)
        
        # Final verdict
        if all(checklist.values()):
            print("✅ TODAY, YOU WERE THE BEST")
            print("   The best isn't built in a day. It's built daily.")
            print("   And today, you built it.")
            self._log_best_day()
            return True
        else:
            print(f"❌ Failed {len(failed)}/{len(checklist)} checks")
            print("\nThe best don't have excuses. They have systems.")
            print("\nFailed at:")
            for item in failed:
                print(f"   • {item}")
            self._log_failure(failed)
            return False
    
    def _check_stake_alignment(self, data: Dict) -> bool:
        """Verify elite plays get bigger stakes"""
        parlays = data.get('parlays', [])
        if not parlays:
            return True
        
        elite = [p for p in parlays if p.get('conviction_tier') == 'ELITE']
        standard = [p for p in parlays if p.get('conviction_tier') == 'STANDARD']
        
        if not elite or not standard:
            return True  # No comparison possible
        
        avg_elite_stake = sum(p.get('stake', 0) for p in elite) / len(elite)
        avg_standard_stake = sum(p.get('stake', 0) for p in standard) / len(standard)
        
        return avg_elite_stake > avg_standard_stake * 1.5
    
    def _check_minimum_threshold(self, data: Dict) -> bool:
        """Verify no weak plays made it through"""
        parlays = data.get('parlays', [])
        for parlay in parlays:
            if parlay.get('average_confidence', 100) < self.min_conviction_threshold:
                return False
        return True
    
    def _check_correlation_safety(self, data: Dict) -> bool:
        """Verify no same-team stacking"""
        parlays = data.get('parlays', [])
        for parlay in parlays:
            plays = parlay.get('plays', [])
            teams = [p.get('team') for p in plays if p.get('team')]
            # Check for duplicates
            if len(teams) != len(set(teams)):
                return False
        return True
    
    def _check_parlay_limit(self, data: Dict) -> bool:
        """Verify parlay count <= 6"""
        parlays = data.get('parlays', [])
        return len(parlays) <= self.max_parlays
    
    def _check_result_tracking(self, data: Dict) -> bool:
        """Verify logging system is active"""
        return os.path.exists('data/bankroll.json')
    
    def _log_best_day(self):
        """Log a successful day"""
        log = self._load_log()
        log['best_days'] = log.get('best_days', [])
        log['best_days'].append({
            'date': datetime.now().strftime('%Y-%m-%d'),
            'status': 'BEST'
        })
        self._save_log(log)
    
    def _log_failure(self, failed_checks: List[str]):
        """Log discipline failures"""
        log = self._load_log()
        log['failures'] = log.get('failures', [])
        log['failures'].append({
            'date': datetime.now().strftime('%Y-%m-%d'),
            'failed_checks': failed_checks
        })
        self._save_log(log)
    
    def _load_log(self) -> Dict:
        """Load daily log"""
        if os.path.exists(self.checklist_file):
            with open(self.checklist_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_log(self, log: Dict):
        """Save daily log"""
        os.makedirs(os.path.dirname(self.checklist_file), exist_ok=True)
        with open(self.checklist_file, 'w') as f:
            json.dump(log, f, indent=2)
    
    def generate_weekly_report(self):
        """Show how often you're being THE BEST"""
        log = self._load_log()
        best_days = len(log.get('best_days', []))
        total_days = best_days + len(log.get('failures', []))
        
        if total_days == 0:
            print("\n📊 No data yet. Start tracking today!")
            return
        
        best_percentage = (best_days / total_days) * 100
        
        print("\n" + "="*70)
        print("📊 THE BEST - WEEKLY DISCIPLINE REPORT")
        print("="*70)
        print(f"Days as THE BEST: {best_days}/{total_days} ({best_percentage:.1f}%)")
        print(f"Days with failures: {total_days - best_days}")
        
        if best_percentage >= 80:
            print("\n🏆 ELITE DISCIPLINE - You're in the top 1%")
        elif best_percentage >= 60:
            print("\n✅ STRONG DISCIPLINE - Keep building")
        else:
            print("\n⚠️ NEEDS WORK - Review your process")
        
        # Show most common failures
        failures = log.get('failures', [])
        if failures:
            print("\n📉 Most Common Failures:")
            all_failed_checks = []
            for f in failures:
                all_failed_checks.extend(f.get('failed_checks', []))
            
            from collections import Counter
            common = Counter(all_failed_checks).most_common(3)
            for check, count in common:
                print(f"   • {check} ({count} times)")
        
        print("="*70)


def test_enforcement():
    """Test the enforcement system"""
    best = ConvictionEnforcer()
    
    # Sample parlays with varying conviction
    test_parlays = [
        {
            'parlay_name': 'LOCK1',
            'combined_probability': 42,
            'average_confidence': 88,
            'stake': 5
        },
        {
            'parlay_name': 'LOCK2',
            'combined_probability': 38,
            'average_confidence': 82,
            'stake': 4
        },
        {
            'parlay_name': 'LOCK3',
            'combined_probability': 35,
            'average_confidence': 75,
            'stake': 3
        },
        {
            'parlay_name': 'LOCK4',
            'combined_probability': 30,
            'average_confidence': 68,
            'stake': 3
        },
        {
            'parlay_name': 'LOCK5',
            'combined_probability': 25,
            'average_confidence': 62,
            'stake': 2
        }
    ]
    
    # Test enforcement
    enforced = best.enforce_conviction_betting(test_parlays)
    
    # Test daily checklist
    session_data = {
        'parlays': enforced
    }
    best.am_i_the_best_today(session_data)
    
    # Show weekly report
    best.generate_weekly_report()


if __name__ == '__main__':
    print("""
    ╔══════════════════════════════════════════════════════════════════╗
    ║                                                                  ║
    ║                         THE BEST                                 ║
    ║                                                                  ║
    ║              Daily Discipline Enforcer                           ║
    ║                                                                  ║
    ║  "The best isn't built in a day. It's built daily."             ║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)
    
    test_enforcement()
