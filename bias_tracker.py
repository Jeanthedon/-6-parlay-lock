#!/usr/bin/env python3
"""
BIAS TRACKER - Integrated NFL Betting Bias Detection
Lightweight module that integrates with optimized_6_parlay_system.py

Tracks over/under distribution and alerts on dangerous bias
"""

import pandas as pd
import json
import os
from datetime import datetime
from typing import Dict, Tuple, List

class BiasTracker:
    """Tracks over/under bias in NFL prop betting"""
    
    def __init__(self, threshold: float = 0.60, min_samples: int = 10):
        """
        Initialize bias tracker
        
        Args:
            threshold: Maximum acceptable ratio (0.60 = 60/40 split)
            min_samples: Minimum bets before checking bias
        """
        self.threshold = threshold
        self.min_samples = min_samples
        self.history_file = "data/parlay_learning_history.json"
    
    def check_slate_bias(self, props_df: pd.DataFrame, verbose: bool = True) -> Tuple[bool, Dict]:
        """
        Check if current slate has dangerous over/under bias
        
        Args:
            props_df: DataFrame with 'prediction' column (OVER/UNDER)
            verbose: Print warnings to console
            
        Returns:
            (is_balanced, bias_report)
        """
        if len(props_df) < self.min_samples:
            return True, {"status": "insufficient_data", "count": len(props_df)}
        
        # Count predictions
        overs = len(props_df[props_df['prediction'].str.upper() == 'OVER'])
        unders = len(props_df[props_df['prediction'].str.upper() == 'UNDER'])
        total = overs + unders
        
        if total == 0:
            return True, {"status": "no_predictions"}
        
        # Calculate ratios
        over_pct = overs / total
        under_pct = unders / total
        
        # Build report
        report = {
            "timestamp": datetime.now().isoformat(),
            "total": total,
            "overs": overs,
            "unders": unders,
            "over_pct": round(over_pct, 3),
            "under_pct": round(under_pct, 3),
            "threshold": self.threshold,
            "status": "balanced"
        }
        
        # Check for bias
        is_balanced = True
        
        if over_pct > self.threshold:
            is_balanced = False
            report["status"] = "OVER_BIAS"
            report["bias_severity"] = "HIGH" if over_pct > 0.70 else "MEDIUM"
            report["message"] = f"🚨 OVER BIAS: {over_pct:.1%} overs (threshold: {self.threshold:.0%})"
            
            if verbose:
                print(f"\n⚠️  BIAS ALERT: {report['message']}")
                print(f"   Overs: {overs} | Unders: {unders} | Total: {total}")
                print(f"   Consider flipping some OVER picks to UNDER\n")
        
        elif under_pct > self.threshold:
            is_balanced = False
            report["status"] = "UNDER_BIAS"
            report["bias_severity"] = "HIGH" if under_pct > 0.70 else "MEDIUM"
            report["message"] = f"🚨 UNDER BIAS: {under_pct:.1%} unders (threshold: {self.threshold:.0%})"
            
            if verbose:
                print(f"\n⚠️  BIAS ALERT: {report['message']}")
                print(f"   Overs: {overs} | Unders: {unders} | Total: {total}")
                print(f"   Consider flipping some UNDER picks to OVER\n")
        else:
            if verbose:
                print(f"✅ Bias Check: {overs} overs / {unders} unders ({over_pct:.1%}/{under_pct:.1%}) - BALANCED")
        
        return is_balanced, report
    
    def auto_balance_predictions(self, props_df: pd.DataFrame, target_ratio: float = 0.55) -> pd.DataFrame:
        """
        Automatically flip predictions to balance over/under ratio
        
        Args:
            props_df: DataFrame with 'prediction' column
            target_ratio: Target over percentage (default 55% to aim for slight over bias)
            
        Returns:
            DataFrame with balanced predictions
        """
        df = props_df.copy()
        
        # Count current state
        overs = (df['prediction'].str.upper() == 'OVER').sum()
        total = len(df)
        
        if total == 0:
            return df
        
        current_over_pct = overs / total
        target_overs = int(total * target_ratio)
        
        # If already balanced, return
        if abs(current_over_pct - target_ratio) < 0.05:
            print(f"✅ Already balanced at {current_over_pct:.1%} overs")
            return df
        
        # Determine how many to flip
        if overs > target_overs:
            # Too many overs, flip some to under
            num_to_flip = overs - target_overs
            over_indices = df[df['prediction'].str.upper() == 'OVER'].index
            
            # Flip the lowest confidence overs
            to_flip = df.loc[over_indices].nsmallest(num_to_flip, 'confidence').index
            df.loc[to_flip, 'prediction'] = 'UNDER'
            
            print(f"🔄 Flipped {num_to_flip} OVER → UNDER to balance slate")
            print(f"   Before: {overs} overs ({current_over_pct:.1%})")
            print(f"   After: {target_overs} overs ({target_ratio:.1%})")
            
        elif overs < target_overs:
            # Too many unders, flip some to over
            num_to_flip = target_overs - overs
            under_indices = df[df['prediction'].str.upper() == 'UNDER'].index
            
            # Flip the highest confidence unders
            to_flip = df.loc[under_indices].nlargest(num_to_flip, 'confidence').index
            df.loc[to_flip, 'prediction'] = 'OVER'
            
            print(f"🔄 Flipped {num_to_flip} UNDER → OVER to balance slate")
            print(f"   Before: {overs} overs ({current_over_pct:.1%})")
            print(f"   After: {target_overs} overs ({target_ratio:.1%})")
        
        return df
    
    def check_market_bias(self, props_df: pd.DataFrame, verbose: bool = True) -> Dict:
        """
        Check bias within specific markets (pass_yards, receptions, etc.)
        
        Returns:
            Dictionary of market-level bias reports
        """
        if 'market' not in props_df.columns:
            return {}
        
        market_reports = {}
        
        for market in props_df['market'].unique():
            market_df = props_df[props_df['market'] == market]
            
            if len(market_df) < 5:  # Skip small samples
                continue
            
            overs = len(market_df[market_df['prediction'].str.upper() == 'OVER'])
            unders = len(market_df[market_df['prediction'].str.upper() == 'UNDER'])
            total = overs + unders
            
            if total == 0:
                continue
            
            over_pct = overs / total
            
            market_reports[market] = {
                "total": total,
                "overs": overs,
                "unders": unders,
                "over_pct": round(over_pct, 3),
                "biased": over_pct > self.threshold or (1 - over_pct) > self.threshold
            }
            
            if verbose and market_reports[market]["biased"]:
                print(f"   📊 {market}: {over_pct:.1%} overs ({overs}/{total})")
        
        return market_reports
    
    def log_bias_check(self, slate_report: Dict, market_reports: Dict = None):
        """Save bias check to history file"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.history_file), exist_ok=True)
            
            # Load existing history
            history = []
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    data = json.load(f)
                    # Handle both list and dict formats
                    if isinstance(data, list):
                        history = data
                    else:
                        history = []
            
            # Add new entry
            entry = {
                "timestamp": datetime.now().isoformat(),
                "slate_bias": slate_report,
                "market_bias": market_reports or {}
            }
            
            history.append(entry)
            
            # Keep only last 100 entries
            history = history[-100:]
            
            # Save updated history
            with open(self.history_file, 'w') as f:
                json.dump(history, f, indent=2)
        
        except Exception as e:
            print(f"Warning: Could not log bias check: {str(e)}")
    
    def get_historical_bias_summary(self, days: int = 30) -> Dict:
        """
        Get summary of historical bias patterns
        
        Returns:
            Summary statistics of recent bias trends
        """
        if not os.path.exists(self.history_file):
            return {"status": "no_history"}
        
        try:
            with open(self.history_file, 'r') as f:
                history = json.load(f)
            
            if not history:
                return {"status": "no_history"}
            
            # Filter to recent entries
            cutoff = datetime.now() - pd.Timedelta(days=days)
            recent = [
                h for h in history 
                if pd.to_datetime(h['timestamp']) >= cutoff
            ]
            
            if not recent:
                return {"status": "no_recent_history"}
            
            # Calculate statistics
            total_slates = len(recent)
            over_biased = sum(1 for h in recent if h['slate_bias'].get('status') == 'OVER_BIAS')
            under_biased = sum(1 for h in recent if h['slate_bias'].get('status') == 'UNDER_BIAS')
            balanced = total_slates - over_biased - under_biased
            
            avg_over_pct = sum(h['slate_bias'].get('over_pct', 0.5) for h in recent) / total_slates
            
            return {
                "status": "success",
                "period_days": days,
                "total_slates": total_slates,
                "over_biased_slates": over_biased,
                "under_biased_slates": under_biased,
                "balanced_slates": balanced,
                "avg_over_percentage": round(avg_over_pct, 3),
                "bias_rate": round((over_biased + under_biased) / total_slates, 3)
            }
        
        except Exception as e:
            return {"status": "error", "message": str(e)}


def quick_bias_check(props_df: pd.DataFrame, threshold: float = 0.60) -> bool:
    """
    Convenience function for quick bias check
    
    Returns:
        True if balanced, False if biased
    """
    tracker = BiasTracker(threshold=threshold)
    is_balanced, report = tracker.check_slate_bias(props_df, verbose=True)
    
    if not is_balanced:
        print(f"\n💡 TIP: Review your picks and consider balancing the over/under split")
    
    return is_balanced


if __name__ == "__main__":
    # Test with sample data
    print("Bias Tracker - Standalone Test\n")
    
    # Create sample data
    sample_props = pd.DataFrame({
        'player': ['Player A', 'Player B', 'Player C', 'Player D', 'Player E',
                   'Player F', 'Player G', 'Player H', 'Player I', 'Player J'],
        'market': ['pass_yards'] * 5 + ['receptions'] * 5,
        'prediction': ['OVER'] * 7 + ['UNDER'] * 3,  # 70/30 split - biased!
        'confidence': [75, 72, 68, 65, 62, 60, 58, 70, 68, 65]
    })
    
    print(f"Testing with {len(sample_props)} props:\n")
    
    tracker = BiasTracker(threshold=0.60)
    
    # Check slate bias
    is_balanced, slate_report = tracker.check_slate_bias(sample_props)
    print(f"\nSlate Balanced: {is_balanced}")
    print(f"Report: {json.dumps(slate_report, indent=2)}\n")
    
    # Check market bias
    print("Market-Level Bias:")
    market_reports = tracker.check_market_bias(sample_props)
    
    # Log the check
    tracker.log_bias_check(slate_report, market_reports)
    
    # Get historical summary
    print("\nHistorical Bias Summary:")
    summary = tracker.get_historical_bias_summary(days=30)
    print(json.dumps(summary, indent=2))
