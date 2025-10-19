#!/usr/bin/env python3
"""
Adaptive Thresholds System
Dynamically adjust quality thresholds based on daily prop pool strength.

Philosophy:
- On strong days (many 70%+ props), be strict
- On weak days (mostly 60% props), lower standards to 3-4 parlays
- Never go below absolute minimum (50% individual, 8% combined)
"""

from typing import Dict, List, Tuple

import pandas as pd


class AdaptiveThresholdManager:
    """Dynamically adjust thresholds based on pool quality"""
    
    # Absolute minimums (never go below)
    ABSOLUTE_MIN_INDIVIDUAL = 50.0
    ABSOLUTE_MIN_COMBINED = 8.0
    
    # Target parlay count range
    TARGET_MIN_PARLAYS = 3
    TARGET_MAX_PARLAYS = 6
    
    def __init__(self, strict_mode: bool = False):
        """
        Initialize threshold manager
        
        Args:
            strict_mode: If True, maintain higher standards regardless of pool quality
        """
        self.strict_mode = strict_mode
        
    def analyze_pool_quality(self, df: pd.DataFrame, confidence_col: str = 'confidence') -> Dict:
        """
        Analyze the quality of available props
        
        Returns dict with:
        - total_props: int
        - median_conf: float
        - p75_conf: float (75th percentile)
        - p90_conf: float (90th percentile)
        - strong_props: int (65%+)
        - quality_tier: str ('excellent', 'good', 'average', 'weak')
        """
        if df.empty:
            return {
                'total_props': 0,
                'median_conf': 0.0,
                'p75_conf': 0.0,
                'p90_conf': 0.0,
                'strong_props': 0,
                'quality_tier': 'weak'
            }
        
        confs = df[confidence_col].values
        
        total = len(df)
        median = float(pd.Series(confs).median())
        p75 = float(pd.Series(confs).quantile(0.75))
        p90 = float(pd.Series(confs).quantile(0.90))
        strong = len(df[df[confidence_col] >= 65])
        
        # Determine quality tier
        if p75 >= 70:
            tier = 'excellent'
        elif p75 >= 65:
            tier = 'good'
        elif median >= 60:
            tier = 'average'
        else:
            tier = 'weak'
        
        return {
            'total_props': total,
            'median_conf': median,
            'p75_conf': p75,
            'p90_conf': p90,
            'strong_props': strong,
            'quality_tier': tier
        }
    
    def calculate_thresholds(self, pool_analysis: Dict) -> Tuple[float, float]:
        """
        Calculate adaptive thresholds based on pool quality
        
        Returns:
            (min_individual_confidence, min_combined_probability)
        """
        if self.strict_mode:
            return 60.0, 12.0  # Strict standards
        
        tier = pool_analysis['quality_tier']
        median = pool_analysis['median_conf']
        p75 = pool_analysis['p75_conf']
        
        # Adaptive thresholds based on quality tier
        if tier == 'excellent':
            # Strong pool: Be selective
            min_individual = max(60.0, median - 5.0)
            min_combined = 12.0
            
        elif tier == 'good':
            # Good pool: Balanced standards
            min_individual = max(58.0, median - 6.0)
            min_combined = 11.0
            
        elif tier == 'average':
            # Average pool: Lower standards to hit target count
            min_individual = max(55.0, median - 7.0)
            min_combined = 10.0
            
        else:  # weak
            # Weak pool: Accept near-threshold props
            min_individual = max(self.ABSOLUTE_MIN_INDIVIDUAL, median - 8.0)
            min_combined = max(self.ABSOLUTE_MIN_COMBINED, 9.0)
        
        # Ensure we don't go below absolute minimums
        min_individual = max(min_individual, self.ABSOLUTE_MIN_INDIVIDUAL)
        min_combined = max(min_combined, self.ABSOLUTE_MIN_COMBINED)
        
        return min_individual, min_combined
    
    def get_adaptive_thresholds(self, df: pd.DataFrame, confidence_col: str = 'confidence') -> Dict:
        """
        Main entry point: Analyze pool and return adaptive thresholds
        
        Returns dict with:
        - min_individual: float
        - min_combined: float
        - pool_analysis: Dict
        - explanation: str
        """
        analysis = self.analyze_pool_quality(df, confidence_col)
        min_individual, min_combined = self.calculate_thresholds(analysis)
        
        # Generate explanation
        tier = analysis['quality_tier']
        median = analysis['median_conf']
        strong = analysis['strong_props']
        total = analysis['total_props']
        
        explanation = (
            f"📊 Pool Quality: {tier.upper()} "
            f"(median {median:.1f}%, {strong}/{total} props 65%+)\n"
            f"🎯 Adaptive Thresholds: {min_individual:.1f}% individual, {min_combined:.1f}% combined"
        )
        
        return {
            'min_individual': min_individual,
            'min_combined': min_combined,
            'pool_analysis': analysis,
            'explanation': explanation
        }


# Standalone testing
if __name__ == '__main__':
    import sys
    
    # Test with sample data
    sample_data = pd.DataFrame({
        'player': ['Player A', 'Player B', 'Player C', 'Player D', 'Player E'],
        'confidence': [65.0, 62.0, 68.0, 61.0, 70.0]
    })
    
    manager = AdaptiveThresholdManager()
    result = manager.get_adaptive_thresholds(sample_data)
    
    print("=" * 60)
    print("ADAPTIVE THRESHOLD MANAGER TEST")
    print("=" * 60)
    print(result['explanation'])
    print()
    print(f"Pool Analysis:")
    for key, val in result['pool_analysis'].items():
        print(f"  {key}: {val}")
    print()
    print(f"✅ Thresholds calculated successfully")
    
    # Test with actual data if CSV exists
    try:
        df = pd.read_csv('data/nfl_props.csv')
        result_live = manager.get_adaptive_thresholds(df)
        print("\n" + "=" * 60)
        print("LIVE DATA TEST (data/nfl_props.csv)")
        print("=" * 60)
        print(result_live['explanation'])
    except FileNotFoundError:
        print("\n⚠️  data/nfl_props.csv not found - skipping live test")
