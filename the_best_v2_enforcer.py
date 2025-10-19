#!/usr/bin/env python3
"""
THE BEST V2 - OCTOBER 16, 2025 REALITY CHECK
Enforces REAL standards: 75% minimum individual legs, 40% combined parlays
Maximum 3 parlays per day - Quality over quantity

TASK 3 ENHANCEMENT: Adaptive Thresholds
Dynamically adjusts standards based on daily prop pool quality
"""

from typing import List, Dict, Any, Optional
import math
import pandas as pd

class TheBestV2:
    """THE BEST - No more garbage parlays + Adaptive Thresholds"""
    
    def __init__(
        self,
        min_individual_confidence: float = 70.0,  # LOWERED from 75% for testing
        min_combined_probability: float = 30.0,   # LOWERED from 40% for testing
        max_daily_parlays: int = 3,               # Maximum parlays per day
        enforce_leg_count: bool = True,           # Force 3-4 legs (sweet spot)
        use_adaptive_thresholds: bool = False,    # NEW: Enable adaptive thresholds
        prop_pool_df: Optional[pd.DataFrame] = None  # NEW: Props for pool analysis
    ):
        """
        Initialize THE BEST V2 with adjusted standards for testing
        
        Args:
            min_individual_confidence: Minimum confidence for ANY leg (70%+)
            min_combined_probability: Minimum combined parlay probability (30%+)
            max_daily_parlays: Maximum parlays to generate per day (3)
            enforce_leg_count: Enforce 3-4 legs per parlay (optimal EV)
            use_adaptive_thresholds: Enable dynamic threshold adjustment (Task 3)
            prop_pool_df: DataFrame of available props for pool quality analysis
        """
        self.use_adaptive_thresholds = use_adaptive_thresholds
        
        # TASK 3: Adaptive Thresholds Integration
        if use_adaptive_thresholds and prop_pool_df is not None:
            try:
                from adaptive_thresholds import AdaptiveThresholdManager
                manager = AdaptiveThresholdManager()
                adaptive_result = manager.get_adaptive_thresholds(prop_pool_df, 'confidence')
                
                # Override thresholds with adaptive values
                self.MIN_INDIVIDUAL_LEG_PROB = adaptive_result['min_individual']
                self.min_combined = adaptive_result['min_combined']
                
                print(f"\n🎯 THE BEST V2 - ADAPTIVE THRESHOLDS ENABLED")
                print(f"{'='*60}")
                print(adaptive_result['explanation'])
                print(f"✅ Maximum Daily Parlays: {max_daily_parlays}")
                print(f"✅ Optimal Leg Count: 3-4 legs")
                print(f"{'='*60}\n")
            except Exception as e:
                print(f"⚠️  Adaptive thresholds failed: {e}")
                print(f"⚠️  Falling back to manual thresholds")
                self.MIN_INDIVIDUAL_LEG_PROB = min_individual_confidence
                self.min_combined = min_combined_probability
        else:
            # Manual thresholds (original behavior)
            self.MIN_INDIVIDUAL_LEG_PROB = min_individual_confidence
            self.min_combined = min_combined_probability
            
            print(f"\n🎯 THE BEST V2 - ADJUSTED STANDARDS (Testing Mode)")
            print(f"{'='*60}")
            print(f"✅ Minimum Individual Leg: {self.MIN_INDIVIDUAL_LEG_PROB}% (lowered from 75%)")
            print(f"✅ Minimum Combined Parlay: {self.min_combined}% (lowered from 40%)")
            print(f"✅ Maximum Daily Parlays: {max_daily_parlays}")
            print(f"✅ Optimal Leg Count: 3-4 legs")
            print(f"⚠️  TESTING MODE - Lower standards to evaluate system")
            print(f"{'='*60}\n")
        
        self.max_parlays = max_daily_parlays
        self.enforce_leg_count = enforce_leg_count
    
    def enforce_the_best_standards(self, parlays: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Enforce THE BEST standards - reject garbage parlays
        
        Returns:
            List of parlays that meet THE BEST standards (may be empty!)
        """
        if not parlays:
            print("⚠️  No parlays to evaluate")
            return []
        
        print(f"\n🔍 THE BEST V2 EVALUATION - {len(parlays)} parlays submitted")
        print("=" * 60)
        
        approved_parlays = []
        rejected_count = 0
        rejection_reasons = []
        
        for idx, parlay in enumerate(parlays, 1):
            parlay_name = parlay.get('name', f'Parlay {idx}')
            legs = parlay.get('legs', [])
            
            print(f"\n📋 Evaluating: {parlay_name}")
            print(f"   Legs: {len(legs)}")
            
            # Check 1: Leg count (3-4 is optimal)
            if self.enforce_leg_count and (len(legs) < 3 or len(legs) > 4):
                reason = f"❌ {parlay_name}: {len(legs)} legs (need 3-4)"
                print(f"   {reason}")
                rejection_reasons.append(reason)
                rejected_count += 1
                continue
            
            # Check 2: Individual leg confidence
            weak_legs = []
            for leg_idx, leg in enumerate(legs, 1):
                confidence = leg.get('confidence', 0)
                if confidence < self.MIN_INDIVIDUAL_LEG_PROB:
                    player = leg.get('player', 'Unknown')
                    market = leg.get('market', 'Unknown')
                    weak_legs.append(f"{player} {market} ({confidence:.1f}%)")
            
            if weak_legs:
                reason = f"❌ {parlay_name}: Weak legs below {self.MIN_INDIVIDUAL_LEG_PROB}%"
                print(f"   {reason}")
                for weak in weak_legs:
                    print(f"      • {weak}")
                rejection_reasons.append(reason)
                rejected_count += 1
                continue
            
            # Check 3: Combined probability
            combined_prob = self._calculate_combined_probability(legs)
            parlay['combined_probability'] = combined_prob
            
            print(f"   Combined Probability: {combined_prob:.1f}%")
            
            if combined_prob < self.min_combined:
                reason = f"❌ {parlay_name}: {combined_prob:.1f}% combined (need {self.min_combined}%+)"
                print(f"   {reason}")
                rejection_reasons.append(reason)
                rejected_count += 1
                continue
            
            # Check 4: Passed all checks
            print(f"   ✅ APPROVED - Meets THE BEST standards")
            approved_parlays.append(parlay)
            
            # Stop at max parlays
            if len(approved_parlays) >= self.max_parlays:
                print(f"\n⚠️  Reached maximum of {self.max_parlays} parlays - stopping evaluation")
                break
        
        # Summary
        print("\n" + "=" * 60)
        print(f"🎯 THE BEST V2 RESULTS:")
        print(f"   ✅ Approved: {len(approved_parlays)}")
        print(f"   ❌ Rejected: {rejected_count}")
        
        if rejection_reasons:
            print(f"\n📊 Rejection Summary:")
            for reason in rejection_reasons:
                print(f"   {reason}")
        
        if len(approved_parlays) == 0:
            print(f"\n🚨 ZERO PARLAYS MEET THE BEST STANDARDS")
            print(f"   THIS IS GOOD - Don't bet garbage!")
            print(f"   Wait for better opportunities.")
        else:
            print(f"\n✅ {len(approved_parlays)} ELITE PARLAYS APPROVED")
            total_stake = sum(p.get('stake', 0) for p in approved_parlays)
            avg_combined = sum(p.get('combined_probability', 0) for p in approved_parlays) / len(approved_parlays)
            print(f"   Total Stake: ${total_stake:.2f}")
            print(f"   Average Combined: {avg_combined:.1f}%")
        
        print("=" * 60)
        
        return approved_parlays
    
    def _calculate_combined_probability(self, legs: List[Dict[str, Any]]) -> float:
        """Calculate combined probability for all legs"""
        if not legs:
            return 0.0
        
        combined = 1.0
        for leg in legs:
            confidence = leg.get('confidence', 0) / 100.0
            combined *= confidence
        
        return combined * 100.0
    
    def am_i_the_best_today(self, approved_parlays: List[Dict[str, Any]]) -> bool:
        """
        Check if today's betting meets THE BEST standards
        
        Returns:
            True if approved parlays meet standards, False otherwise
        """
        if not approved_parlays:
            print("\n💊 RED PILL: No parlays approved today")
            print("   THE BEST don't bet when there's no edge")
            print("   This is DISCIPLINE - your bankroll thanks you")
            return False
        
        avg_combined = sum(p.get('combined_probability', 0) for p in approved_parlays) / len(approved_parlays)
        
        if avg_combined < self.min_combined:
            print(f"\n⚠️  Average combined probability: {avg_combined:.1f}%")
            print(f"   Below THE BEST minimum: {self.min_combined}%")
            return False
        
        print(f"\n✅ YES - YOU'RE THE BEST TODAY")
        print(f"   {len(approved_parlays)} elite parlays")
        print(f"   Average combined: {avg_combined:.1f}%")
        print(f"   This is conviction betting, not gambling")
        
        return True
    
    def generate_reality_check_report(self, original_parlays: List[Dict[str, Any]], 
                                     approved_parlays: List[Dict[str, Any]]) -> str:
        """Generate a reality check report comparing original vs approved"""
        
        report = []
        report.append("\n" + "=" * 70)
        report.append("🚨 THE BEST V2 - REALITY CHECK REPORT")
        report.append("=" * 70)
        
        report.append(f"\n📊 ORIGINAL SUBMISSION:")
        report.append(f"   Parlays: {len(original_parlays)}")
        
        if original_parlays:
            orig_combined = [self._calculate_combined_probability(p.get('legs', [])) 
                           for p in original_parlays]
            report.append(f"   Combined Range: {min(orig_combined):.1f}% - {max(orig_combined):.1f}%")
            report.append(f"   Average: {sum(orig_combined)/len(orig_combined):.1f}%")
        
        report.append(f"\n✅ APPROVED BY THE BEST:")
        report.append(f"   Parlays: {len(approved_parlays)}")
        
        if approved_parlays:
            app_combined = [p.get('combined_probability', 0) for p in approved_parlays]
            report.append(f"   Combined Range: {min(app_combined):.1f}% - {max(app_combined):.1f}%")
            report.append(f"   Average: {sum(app_combined)/len(app_combined):.1f}%")
        
        report.append(f"\n❌ REJECTED:")
        report.append(f"   Count: {len(original_parlays) - len(approved_parlays)}")
        
        if len(approved_parlays) < len(original_parlays):
            report.append(f"   Reason: Below THE BEST standards")
            report.append(f"           (Need {self.MIN_INDIVIDUAL_LEG_PROB}% individual, {self.min_combined}% combined)")
        
        report.append(f"\n💡 THE BEST PHILOSOPHY:")
        report.append(f"   'Quality over quantity - Every rejected parlay saves money'")
        report.append(f"   'Discipline = Bankroll survival'")
        report.append(f"   'Zero bets is better than bad bets'")
        
        report.append("=" * 70)
        
        return "\n".join(report)


def test_the_best_v2():
    """Test THE BEST V2 with real October 16 data"""
    
    # Simulate the weak parlays from today's run
    weak_parlays = [
        {
            'name': 'LOCK1_FORTRESS',
            'legs': [
                {'player': 'Lamar Jackson', 'market': 'pass+rush', 'confidence': 79.2},
                {'player': 'CeeDee Lamb', 'market': 'receptions', 'confidence': 88.8},
                {'player': 'Travis Kelce', 'market': 'receptions', 'confidence': 87.7},
                {'player': 'Tyreek Hill', 'market': 'receiving yards', 'confidence': 85.9}
            ],
            'stake': 5.0
        },
        {
            'name': 'LOCK2_CRUSHER',
            'legs': [
                {'player': 'Bijan Robinson', 'market': 'rush yards', 'confidence': 75.8},
                {'player': 'Ja\'Marr Chase', 'market': 'receptions', 'confidence': 85.5},
                {'player': 'Stefon Diggs', 'market': 'receptions', 'confidence': 84.4},
                {'player': 'Josh Allen', 'market': 'pass tds', 'confidence': 74.8}
            ],
            'stake': 4.0
        },
        {
            'name': 'LOCK3_MIXED',
            'legs': [
                {'player': 'Marvin Harrison', 'market': 'receiving yards', 'confidence': 73.1},
                {'player': 'James Cook', 'market': 'rush yards', 'confidence': 69.7},  # TOO LOW
                {'player': 'Mike Evans', 'market': 'receiving yards', 'confidence': 73.1},
                {'player': 'Patrick Mahomes', 'market': 'pass yards', 'confidence': 74.8}
            ],
            'stake': 3.5
        },
        {
            'name': 'LOCK4_PRODUCER',
            'legs': [
                {'player': 'Dak Prescott', 'market': 'pass yards', 'confidence': 68.7},  # TOO LOW
                {'player': 'DK Metcalf', 'market': 'receptions', 'confidence': 79.7},
                {'player': 'De\'Von Achane', 'market': 'rush+rec', 'confidence': 68.7},  # TOO LOW
                {'player': 'Kyler Murray', 'market': 'pass+rush', 'confidence': 67.7}  # TOO LOW
            ],
            'stake': 3.0
        },
        {
            'name': 'LOCK5_VALUE',
            'legs': [
                {'player': 'Joe Burrow', 'market': 'pass yards', 'confidence': 66.7},  # TOO LOW
                {'player': 'Deebo Samuel', 'market': 'receiving yards', 'confidence': 71.1},
                {'player': 'George Pickens', 'market': 'receiving yards', 'confidence': 70.1},
                {'player': 'Jared Goff', 'market': 'pass tds', 'confidence': 53.4}  # WAY TOO LOW
            ],
            'stake': 2.5
        }
    ]
    
    # Initialize THE BEST V2
    the_best = TheBestV2(
        min_individual_confidence=75.0,
        min_combined_probability=40.0,
        max_daily_parlays=3
    )
    
    # Enforce standards
    approved = the_best.enforce_the_best_standards(weak_parlays)
    
    # Check if we're THE BEST today
    the_best.am_i_the_best_today(approved)
    
    # Generate report
    report = the_best.generate_reality_check_report(weak_parlays, approved)
    print(report)
    
    return approved


if __name__ == "__main__":
    print("🎯 THE BEST V2 - OCTOBER 16, 2025 REALITY CHECK\n")
    approved_parlays = test_the_best_v2()
    
    if approved_parlays:
        print(f"\n✅ {len(approved_parlays)} parlays approved for betting")
    else:
        print(f"\n🚨 ZERO parlays approved - DON'T BET TODAY")
        print("   THE BEST wait for edges, they don't force bets")
