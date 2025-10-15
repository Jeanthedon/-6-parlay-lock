#!/usr/bin/env python3
"""
CONFIDENCE CALIBRATION UTILITY
Analyzes real betting results to reduce overconfidence

Uses historical data to calculate:
1. Hit rates by confidence bucket (e.g., 75% confidence bets that hit 65% = overconfident)
2. Hit rates by market type (e.g., passing yards vs rushing TDs)
3. Calibration multipliers to align predicted confidence with actual performance

Priority #4: Calibrate confidence scores
"""

import sqlite3
import json
import os
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime
from collections import defaultdict
import pandas as pd


class ConfidenceCalibrator:
    """Calibrates confidence scores based on actual betting results"""
    
    def __init__(self, 
                 results_db_path: str = "data/results.db",
                 learning_history_path: str = "data/parlay_learning_history.json"):
        self.results_db_path = results_db_path
        self.learning_history_path = learning_history_path
        self.calibration_data = self._analyze_all_results()
    
    def _analyze_all_results(self) -> Dict[str, Any]:
        """Analyze all available results from multiple sources"""
        calibration = {
            'by_confidence_bucket': {},
            'by_market': {},
            'overall': {},
            'recommendations': {},
            'last_updated': datetime.now().isoformat()
        }
        
        # Analyze results from SQLite database
        if os.path.exists(self.results_db_path):
            db_stats = self._analyze_results_db()
            calibration['by_confidence_bucket'].update(db_stats['by_confidence'])
            calibration['by_market'].update(db_stats['by_market'])
            calibration['overall']['results_db'] = db_stats['overall']
        
        # Analyze results from learning history JSON
        if os.path.exists(self.learning_history_path):
            history_stats = self._analyze_learning_history()
            self._merge_stats(calibration['by_confidence_bucket'], history_stats['by_confidence'])
            self._merge_stats(calibration['by_market'], history_stats['by_market'])
            calibration['overall']['learning_history'] = history_stats['overall']
        
        # Calculate calibration multipliers
        calibration['recommendations'] = self._generate_calibration_multipliers(calibration)
        
        return calibration
    
    def _analyze_results_db(self) -> Dict[str, Any]:
        """Analyze results from SQLite database"""
        conn = sqlite3.connect(self.results_db_path)
        cursor = conn.cursor()
        
        stats = {
            'by_confidence': {},
            'by_market': {},
            'overall': {}
        }
        
        # Query all predictions with results
        query = """
        SELECT 
            p.confidence,
            p.market,
            p.recommendation,
            r.hit
        FROM predictions p
        JOIN results r ON p.id = r.prediction_id
        WHERE r.hit IS NOT NULL
        """
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            print("⚠️  No results found in database")
            return stats
        
        # Organize by confidence buckets (5% increments)
        confidence_buckets = defaultdict(lambda: {'total': 0, 'hits': 0})
        market_stats = defaultdict(lambda: {'total': 0, 'hits': 0})
        
        total_bets = 0
        total_hits = 0
        
        for confidence, market, recommendation, hit in rows:
            if confidence is None or hit is None:
                continue
            
            total_bets += 1
            if hit == 1:
                total_hits += 1
            
            # Confidence bucket (round to nearest 5)
            conf_bucket = int(round(confidence / 5.0) * 5)
            confidence_buckets[conf_bucket]['total'] += 1
            if hit == 1:
                confidence_buckets[conf_bucket]['hits'] += 1
            
            # Market stats
            market_stats[market]['total'] += 1
            if hit == 1:
                market_stats[market]['hits'] += 1
        
        # Calculate hit rates
        for bucket, data in confidence_buckets.items():
            hit_rate = (data['hits'] / data['total'] * 100) if data['total'] > 0 else 0
            stats['by_confidence'][bucket] = {
                'hit_rate': round(hit_rate, 1),
                'sample_size': data['total'],
                'expected': bucket,
                'actual': round(hit_rate, 1),
                'overconfidence': round(bucket - hit_rate, 1)
            }
        
        for market, data in market_stats.items():
            hit_rate = (data['hits'] / data['total'] * 100) if data['total'] > 0 else 0
            stats['by_market'][market] = {
                'hit_rate': round(hit_rate, 1),
                'sample_size': data['total']
            }
        
        stats['overall'] = {
            'total_bets': total_bets,
            'total_hits': total_hits,
            'hit_rate': round((total_hits / total_bets * 100) if total_bets > 0 else 0, 1)
        }
        
        return stats
    
    def _analyze_learning_history(self) -> Dict[str, Any]:
        """Analyze results from parlay learning history JSON"""
        with open(self.learning_history_path, 'r') as f:
            history = json.load(f)
        
        stats = {
            'by_confidence': {},
            'by_market': {},
            'overall': {}
        }
        
        confidence_buckets = defaultdict(lambda: {'total': 0, 'hits': 0})
        market_stats = defaultdict(lambda: {'total': 0, 'hits': 0})
        
        total_legs = 0
        total_hits = 0
        
        for timestamp, entry in history.items():
            if 'learning_analysis' not in entry:
                continue
            
            for leg in entry['learning_analysis'].get('legs_analysis', []):
                confidence = leg.get('confidence', 0) * 100  # Convert to percentage
                market = leg.get('prop')
                result = leg.get('result')
                
                if confidence and market and result:
                    total_legs += 1
                    hit = 1 if result == 'HIT' else 0
                    if hit:
                        total_hits += 1
                    
                    # Confidence bucket
                    conf_bucket = int(round(confidence / 5.0) * 5)
                    confidence_buckets[conf_bucket]['total'] += 1
                    if hit:
                        confidence_buckets[conf_bucket]['hits'] += 1
                    
                    # Market stats
                    market_stats[market]['total'] += 1
                    if hit:
                        market_stats[market]['hits'] += 1
        
        # Calculate hit rates
        for bucket, data in confidence_buckets.items():
            hit_rate = (data['hits'] / data['total'] * 100) if data['total'] > 0 else 0
            stats['by_confidence'][bucket] = {
                'hit_rate': round(hit_rate, 1),
                'sample_size': data['total'],
                'expected': bucket,
                'actual': round(hit_rate, 1),
                'overconfidence': round(bucket - hit_rate, 1)
            }
        
        for market, data in market_stats.items():
            hit_rate = (data['hits'] / data['total'] * 100) if data['total'] > 0 else 0
            stats['by_market'][market] = {
                'hit_rate': round(hit_rate, 1),
                'sample_size': data['total']
            }
        
        stats['overall'] = {
            'total_legs': total_legs,
            'total_hits': total_hits,
            'hit_rate': round((total_hits / total_legs * 100) if total_legs > 0 else 0, 1)
        }
        
        return stats
    
    def _merge_stats(self, target: Dict, source: Dict):
        """Merge statistics from different sources"""
        for key, source_data in source.items():
            if key in target:
                # Average the hit rates weighted by sample size
                target_size = target[key]['sample_size']
                source_size = source_data['sample_size']
                total_size = target_size + source_size
                
                if total_size > 0:
                    target[key]['hit_rate'] = round(
                        (target[key]['hit_rate'] * target_size + 
                         source_data['hit_rate'] * source_size) / total_size,
                        1
                    )
                    target[key]['sample_size'] = total_size
            else:
                target[key] = source_data
    
    def _generate_calibration_multipliers(self, calibration: Dict) -> Dict[str, Any]:
        """Generate recommended calibration multipliers based on analysis"""
        recommendations = {
            'confidence_adjustments': {},
            'market_multipliers': {},
            'global_multiplier': 1.0,
            'min_sample_size': 10
        }
        
        # Confidence bucket adjustments
        for bucket, data in calibration['by_confidence_bucket'].items():
            if data['sample_size'] >= recommendations['min_sample_size']:
                # Calculate multiplier to align predicted with actual
                if data['expected'] > 0:
                    multiplier = data['actual'] / data['expected']
                    recommendations['confidence_adjustments'][bucket] = {
                        'multiplier': round(multiplier, 3),
                        'adjustment': round(data['actual'] - data['expected'], 1),
                        'reason': f"Expected {data['expected']}%, actually hit {data['actual']}%"
                    }
        
        # Market-specific multipliers
        overall_hit_rate = self._get_overall_hit_rate(calibration)
        
        for market, data in calibration['by_market'].items():
            if data['sample_size'] >= recommendations['min_sample_size']:
                # Compare market hit rate to overall
                if overall_hit_rate > 0:
                    market_multiplier = data['hit_rate'] / overall_hit_rate
                    
                    # Categorize variance
                    if market_multiplier >= 1.1:
                        variance = 'low'  # More predictable
                    elif market_multiplier <= 0.9:
                        variance = 'high'  # Less predictable
                    else:
                        variance = 'medium'
                    
                    recommendations['market_multipliers'][market] = {
                        'multiplier': round(market_multiplier, 3),
                        'hit_rate': data['hit_rate'],
                        'variance': variance,
                        'sample_size': data['sample_size']
                    }
        
        # Global multiplier (reduce overall overconfidence)
        if overall_hit_rate > 0 and overall_hit_rate < 75:
            # If overall hit rate is below 75%, apply global reduction
            recommendations['global_multiplier'] = round(overall_hit_rate / 75.0, 3)
        
        return recommendations
    
    def _get_overall_hit_rate(self, calibration: Dict) -> float:
        """Calculate overall hit rate across all sources"""
        total_bets = 0
        weighted_hit_rate = 0
        
        for source_data in calibration['overall'].values():
            if 'total_bets' in source_data:
                total_bets += source_data['total_bets']
                weighted_hit_rate += source_data['hit_rate'] * source_data['total_bets']
            elif 'total_legs' in source_data:
                total_bets += source_data['total_legs']
                weighted_hit_rate += source_data['hit_rate'] * source_data['total_legs']
        
        return (weighted_hit_rate / total_bets) if total_bets > 0 else 0
    
    def generate_calibration_config(self, output_path: str = "data/override/calibration_config.json"):
        """Generate calibration config file"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        config = {
            'version': '1.0',
            'last_updated': datetime.now().isoformat(),
            'enabled': True,
            'global_multiplier': self.calibration_data['recommendations'].get('global_multiplier', 1.0),
            'confidence_adjustments': self.calibration_data['recommendations'].get('confidence_adjustments', {}),
            'market_multipliers': self.calibration_data['recommendations'].get('market_multipliers', {}),
            'variance_penalties': {
                'high': -5.0,  # Reduce confidence by 5% for high variance
                'medium': -2.0,  # Reduce by 2% for medium variance
                'low': 0.0  # No penalty for low variance
            },
            'min_confidence_floor': 50.0,
            'max_confidence_cap': 95.0,
            'notes': 'Auto-generated calibration based on real betting results'
        }
        
        with open(output_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"✅ Calibration config saved: {output_path}")
        return config
    
    def display_calibration_report(self):
        """Display comprehensive calibration report"""
        print("\n" + "="*80)
        print("📊 CONFIDENCE CALIBRATION REPORT")
        print("="*80)
        
        # Overall performance
        print("\n🎯 OVERALL PERFORMANCE:")
        overall_hit_rate = self._get_overall_hit_rate(self.calibration_data)
        print(f"   Overall Hit Rate: {overall_hit_rate:.1f}%")
        
        for source, data in self.calibration_data['overall'].items():
            if 'total_bets' in data:
                print(f"   {source}: {data['total_hits']}/{data['total_bets']} ({data['hit_rate']}%)")
            elif 'total_legs' in data:
                print(f"   {source}: {data['total_hits']}/{data['total_legs']} ({data['hit_rate']}%)")
        
        # Confidence bucket analysis
        print("\n📈 CONFIDENCE CALIBRATION:")
        print("   Bucket | Expected | Actual | Overconfidence | Sample Size")
        print("   " + "-"*60)
        
        buckets = sorted(self.calibration_data['by_confidence_bucket'].keys())
        for bucket in buckets:
            data = self.calibration_data['by_confidence_bucket'][bucket]
            print(f"   {bucket:>3}%   | {data['expected']:>3}%     | {data['actual']:>3}%   | {data['overconfidence']:>+6.1f}%       | {data['sample_size']:>3}")
        
        # Market analysis
        print("\n🎲 MARKET PERFORMANCE:")
        print("   Market                    | Hit Rate | Sample | Variance")
        print("   " + "-"*60)
        
        for market in sorted(self.calibration_data['by_market'].keys()):
            data = self.calibration_data['by_market'][market]
            multiplier_data = self.calibration_data['recommendations']['market_multipliers'].get(market, {})
            variance = multiplier_data.get('variance', 'unknown')
            print(f"   {market:<24} | {data['hit_rate']:>5.1f}%   | {data['sample_size']:>6} | {variance}")
        
        # Recommendations
        print("\n💡 CALIBRATION RECOMMENDATIONS:")
        
        global_mult = self.calibration_data['recommendations'].get('global_multiplier', 1.0)
        if global_mult < 1.0:
            print(f"   🔻 Global Multiplier: {global_mult:.3f}")
            print(f"      Apply {(1-global_mult)*100:.1f}% reduction to all confidence scores")
        else:
            print("   ✅ No global adjustment needed")
        
        # Confidence adjustments
        conf_adj = self.calibration_data['recommendations'].get('confidence_adjustments', {})
        if conf_adj:
            print("\n   📊 Confidence Bucket Adjustments:")
            for bucket in sorted(conf_adj.keys()):
                adj_data = conf_adj[bucket]
                print(f"      {bucket}% confidence: {adj_data['adjustment']:+.1f}% adjustment ({adj_data['reason']})")
        
        # Market multipliers
        market_mults = self.calibration_data['recommendations'].get('market_multipliers', {})
        if market_mults:
            print("\n   🎲 Market-Specific Multipliers:")
            for market in sorted(market_mults.keys(), key=lambda m: market_mults[m]['multiplier']):
                mult_data = market_mults[market]
                emoji = "🔴" if mult_data['variance'] == 'high' else "🟡" if mult_data['variance'] == 'medium' else "🟢"
                print(f"      {emoji} {market}: {mult_data['multiplier']:.3f}x ({mult_data['variance']} variance, {mult_data['hit_rate']:.1f}% hit rate)")
        
        print("\n" + "="*80)
    
    def apply_calibration_to_confidence(self, 
                                       base_confidence: float, 
                                       market: str,
                                       config: Optional[Dict] = None) -> float:
        """
        Apply calibration to a confidence score
        
        Args:
            base_confidence: Raw confidence score (0-100)
            market: Market type (e.g., 'Passing Yards', 'Rushing TDs')
            config: Calibration config (if None, loads from file)
        
        Returns:
            Calibrated confidence score
        """
        if config is None:
            config_path = "data/override/calibration_config.json"
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    config = json.load(f)
            else:
                # No calibration available, return base
                return base_confidence
        
        if not config.get('enabled', False):
            return base_confidence
        
        calibrated = base_confidence
        
        # Step 1: Apply global multiplier
        global_mult = config.get('global_multiplier', 1.0)
        calibrated *= global_mult
        
        # Step 2: Apply confidence bucket adjustment
        conf_bucket = int(round(base_confidence / 5.0) * 5)
        conf_adjustments = config.get('confidence_adjustments', {})
        if str(conf_bucket) in conf_adjustments:
            adjustment = conf_adjustments[str(conf_bucket)].get('adjustment', 0)
            calibrated += adjustment
        
        # Step 3: Apply market multiplier
        market_multipliers = config.get('market_multipliers', {})
        if market in market_multipliers:
            market_mult = market_multipliers[market].get('multiplier', 1.0)
            calibrated *= market_mult
        
        # Step 4: Apply variance penalty
        variance_penalties = config.get('variance_penalties', {})
        if market in market_multipliers:
            variance = market_multipliers[market].get('variance', 'medium')
            penalty = variance_penalties.get(variance, 0)
            calibrated += penalty
        
        # Step 5: Clamp to floor/cap
        min_conf = config.get('min_confidence_floor', 50.0)
        max_conf = config.get('max_confidence_cap', 95.0)
        calibrated = max(min_conf, min(max_conf, calibrated))
        
        return round(calibrated, 1)


def main():
    """Run calibration analysis and generate config"""
    print("\n🎯 CONFIDENCE CALIBRATION UTILITY")
    print("="*80)
    print("Analyzing historical betting results...\n")
    
    calibrator = ConfidenceCalibrator()
    
    # Display report
    calibrator.display_calibration_report()
    
    # Generate config
    print("\n📝 Generating calibration config...")
    config = calibrator.generate_calibration_config()
    
    print("\n✅ CALIBRATION COMPLETE")
    print("\n💡 Next Steps:")
    print("   1. Review calibration report above")
    print("   2. Check data/override/calibration_config.json")
    print("   3. Calibration will auto-apply in your betting system")
    print("   4. Re-run this utility weekly to update calibration")
    print("\n" + "="*80)


if __name__ == "__main__":
    main()
