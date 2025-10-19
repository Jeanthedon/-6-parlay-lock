#!/usr/bin/env python3
"""
PERFORMANCE DASHBOARD - Task 5
Tracks betting results and generates comprehensive analytics

Features:
- ROI calculation by tier (high-confidence, FLEX, overall)
- Hit rate analysis (individual legs, full parlays)
- Confidence calibration accuracy
- Profit/loss tracking over time
- Market performance breakdown
- Matplotlib visualizations
- CSV/JSON export for historical analysis

Usage:
    from performance_dashboard import PerformanceDashboard
    
    dashboard = PerformanceDashboard()
    dashboard.log_parlay_result(parlay_name, stake, odds, won, legs)
    dashboard.generate_report()
    dashboard.create_visualizations()
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
import numpy as np


class PerformanceDashboard:
    """
    Performance tracking and analytics dashboard
    Integrates with real_time_calibrator.py for outcome logging
    """
    
    def __init__(self, history_file: str = "data/performance_history.json"):
        """
        Initialize performance dashboard
        
        Args:
            history_file: Path to JSON file storing historical results
        """
        self.history_file = history_file
        self.history = self._load_history()
        
        print(f"📊 Performance Dashboard Initialized")
        print(f"   History file: {history_file}")
        print(f"   Total parlays logged: {len(self.history.get('parlays', []))}")
    
    def _load_history(self) -> Dict[str, Any]:
        """Load historical performance data from JSON"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading history: {e}")
                return self._create_empty_history()
        else:
            return self._create_empty_history()
    
    def _create_empty_history(self) -> Dict[str, Any]:
        """Create empty history structure"""
        return {
            'created': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat(),
            'parlays': [],
            'summary': {
                'total_wagered': 0.0,
                'total_won': 0.0,
                'net_profit': 0.0,
                'roi_percentage': 0.0,
                'parlays_won': 0,
                'parlays_lost': 0,
                'win_rate': 0.0
            }
        }
    
    def _save_history(self) -> None:
        """Save history to JSON file"""
        self.history['last_updated'] = datetime.now().isoformat()
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(self.history_file), exist_ok=True)
        
        with open(self.history_file, 'w') as f:
            json.dump(self.history, indent=2, fp=f)
    
    def log_parlay_result(
        self,
        parlay_name: str,
        stake: float,
        odds: float,
        won: bool,
        legs: List[Dict[str, Any]],
        tier: str = "high-confidence",
        date: Optional[str] = None
    ) -> None:
        """
        Log a parlay result
        
        Args:
            parlay_name: Name of parlay (e.g., "THE FORTRESS")
            stake: Amount wagered ($)
            odds: Decimal odds (e.g., 6.5 for +550)
            won: True if parlay won, False if lost
            legs: List of leg dictionaries with player, market, confidence, hit
            tier: "high-confidence" or "FLEX"
            date: Optional date string (ISO format), defaults to now
        """
        if date is None:
            date = datetime.now().isoformat()
        
        # Calculate payout
        payout = stake * odds if won else 0.0
        profit = payout - stake
        
        # Calculate leg hit rate
        legs_hit = sum(1 for leg in legs if leg.get('hit', False))
        legs_total = len(legs)
        leg_hit_rate = (legs_hit / legs_total * 100) if legs_total > 0 else 0.0
        
        # Create parlay record
        record = {
            'date': date,
            'name': parlay_name,
            'tier': tier,
            'stake': stake,
            'odds': odds,
            'won': won,
            'payout': payout,
            'profit': profit,
            'legs': legs,
            'legs_hit': legs_hit,
            'legs_total': legs_total,
            'leg_hit_rate': leg_hit_rate
        }
        
        # Add to history
        self.history['parlays'].append(record)
        
        # Update summary
        self._update_summary()
        
        # Save to disk
        self._save_history()
        
        print(f"✅ Logged result: {parlay_name} - {'WON' if won else 'LOST'} ${profit:+.2f}")
    
    def _update_summary(self) -> None:
        """Recalculate summary statistics"""
        parlays = self.history['parlays']
        
        if not parlays:
            return
        
        total_wagered = sum(p['stake'] for p in parlays)
        total_won = sum(p['payout'] for p in parlays)
        net_profit = total_won - total_wagered
        roi_percentage = (net_profit / total_wagered * 100) if total_wagered > 0 else 0.0
        
        parlays_won = sum(1 for p in parlays if p['won'])
        parlays_lost = len(parlays) - parlays_won
        win_rate = (parlays_won / len(parlays) * 100) if parlays else 0.0
        
        self.history['summary'] = {
            'total_wagered': total_wagered,
            'total_won': total_won,
            'net_profit': net_profit,
            'roi_percentage': roi_percentage,
            'parlays_won': parlays_won,
            'parlays_lost': parlays_lost,
            'win_rate': win_rate
        }
    
    def generate_report(self, days: Optional[int] = None) -> str:
        """
        Generate comprehensive performance report
        
        Args:
            days: Optional filter for last N days (None = all time)
            
        Returns:
            Formatted report string
        """
        parlays = self._filter_by_days(self.history['parlays'], days)
        
        if not parlays:
            return "📊 No parlays logged yet"
        
        # Calculate metrics
        total_wagered = sum(p['stake'] for p in parlays)
        total_won = sum(p['payout'] for p in parlays)
        net_profit = total_won - total_wagered
        roi = (net_profit / total_wagered * 100) if total_wagered > 0 else 0.0
        
        won = sum(1 for p in parlays if p['won'])
        lost = len(parlays) - won
        win_rate = (won / len(parlays) * 100) if parlays else 0.0
        
        # Tier breakdown
        high_conf = [p for p in parlays if p['tier'] == 'high-confidence']
        flex = [p for p in parlays if 'FLEX' in p['tier']]
        
        # Leg analysis
        all_legs = [leg for p in parlays for leg in p['legs']]
        legs_hit = sum(1 for leg in all_legs if leg.get('hit', False))
        legs_total = len(all_legs)
        leg_hit_rate = (legs_hit / legs_total * 100) if legs_total > 0 else 0.0
        
        # Build report
        period = f"Last {days} days" if days else "All Time"
        report = "\n" + "="*70 + "\n"
        report += f"📊 PERFORMANCE DASHBOARD - {period}\n"
        report += "="*70 + "\n"
        
        report += f"\n💰 OVERALL PERFORMANCE\n"
        report += f"   Total Wagered: ${total_wagered:.2f}\n"
        report += f"   Total Won: ${total_won:.2f}\n"
        report += f"   Net Profit: ${net_profit:+.2f}\n"
        report += f"   ROI: {roi:+.2f}%\n"
        report += f"   Parlays: {won}W - {lost}L ({win_rate:.1f}% win rate)\n"
        
        report += f"\n📈 LEG PERFORMANCE\n"
        report += f"   Individual Legs: {legs_hit}/{legs_total} hit ({leg_hit_rate:.1f}%)\n"
        
        if high_conf:
            hc_won = sum(1 for p in high_conf if p['won'])
            hc_total = len(high_conf)
            hc_wagered = sum(p['stake'] for p in high_conf)
            hc_profit = sum(p['profit'] for p in high_conf)
            hc_roi = (hc_profit / hc_wagered * 100) if hc_wagered > 0 else 0.0
            
            report += f"\n🔥 HIGH-CONFIDENCE TIER\n"
            report += f"   Parlays: {hc_won}W - {hc_total - hc_won}L ({hc_won/hc_total*100:.1f}%)\n"
            report += f"   Wagered: ${hc_wagered:.2f}\n"
            report += f"   Profit: ${hc_profit:+.2f}\n"
            report += f"   ROI: {hc_roi:+.2f}%\n"
        
        if flex:
            flex_won = sum(1 for p in flex if p['won'])
            flex_total = len(flex)
            flex_wagered = sum(p['stake'] for p in flex)
            flex_profit = sum(p['profit'] for p in flex)
            flex_roi = (flex_profit / flex_wagered * 100) if flex_wagered > 0 else 0.0
            
            report += f"\n💪 FLEX TIER\n"
            report += f"   Parlays: {flex_won}W - {flex_total - flex_won}L ({flex_won/flex_total*100:.1f}%)\n"
            report += f"   Wagered: ${flex_wagered:.2f}\n"
            report += f"   Profit: ${flex_profit:+.2f}\n"
            report += f"   ROI: {flex_roi:+.2f}%\n"
        
        # Recent performance
        if len(parlays) >= 10:
            recent = parlays[-10:]
            recent_won = sum(1 for p in recent if p['won'])
            recent_profit = sum(p['profit'] for p in recent)
            
            report += f"\n📅 LAST 10 PARLAYS\n"
            report += f"   Record: {recent_won}W - {10-recent_won}L\n"
            report += f"   Profit: ${recent_profit:+.2f}\n"
        
        # Confidence calibration
        report += self._analyze_confidence_calibration(parlays)
        
        # Market analysis
        report += self._analyze_market_performance(parlays)
        
        report += "\n" + "="*70 + "\n"
        
        return report
    
    def _filter_by_days(self, parlays: List[Dict], days: Optional[int]) -> List[Dict]:
        """Filter parlays to last N days"""
        if days is None:
            return parlays
        
        cutoff = datetime.now() - timedelta(days=days)
        filtered = []
        
        for p in parlays:
            try:
                parlay_date = datetime.fromisoformat(p['date'])
                if parlay_date >= cutoff:
                    filtered.append(p)
            except:
                continue
        
        return filtered
    
    def _analyze_confidence_calibration(self, parlays: List[Dict]) -> str:
        """Analyze how well predicted confidence matches actual outcomes"""
        report = f"\n🎯 CONFIDENCE CALIBRATION\n"
        
        # Group legs by confidence bucket
        buckets = {
            '58-60%': [],
            '60-62%': [],
            '62-65%': [],
            '65%+': []
        }
        
        for p in parlays:
            for leg in p['legs']:
                conf = leg.get('confidence', 0)
                hit = leg.get('hit', False)
                
                if conf < 60:
                    buckets['58-60%'].append(hit)
                elif conf < 62:
                    buckets['60-62%'].append(hit)
                elif conf < 65:
                    buckets['62-65%'].append(hit)
                else:
                    buckets['65%+'].append(hit)
        
        for bucket, hits in buckets.items():
            if hits:
                hit_rate = sum(hits) / len(hits) * 100
                total = len(hits)
                report += f"   {bucket}: {hit_rate:.1f}% hit rate ({sum(hits)}/{total})\n"
        
        return report
    
    def _analyze_market_performance(self, parlays: List[Dict]) -> str:
        """Analyze performance by market type"""
        report = f"\n📊 TOP MARKETS\n"
        
        # Aggregate by market
        market_stats: Dict[str, Dict[str, int]] = {}
        
        for p in parlays:
            for leg in p['legs']:
                market = leg.get('market', 'Unknown')
                hit = leg.get('hit', False)
                
                if market not in market_stats:
                    market_stats[market] = {'hit': 0, 'total': 0}
                
                market_stats[market]['total'] += 1
                if hit:
                    market_stats[market]['hit'] += 1
        
        # Sort by total volume
        sorted_markets = sorted(
            market_stats.items(),
            key=lambda x: x[1]['total'],
            reverse=True
        )[:5]
        
        for market, stats in sorted_markets:
            hit_rate = (stats['hit'] / stats['total'] * 100) if stats['total'] > 0 else 0
            report += f"   {market}: {hit_rate:.1f}% ({stats['hit']}/{stats['total']})\n"
        
        return report
    
    def create_visualizations(self, output_dir: str = "deployment_results/charts") -> None:
        """
        Generate matplotlib visualizations
        
        Args:
            output_dir: Directory to save chart images
        """
        try:
            import matplotlib.pyplot as plt
            import matplotlib.dates as mdates
        except ImportError:
            print("⚠️  Matplotlib not installed. Run: pip install matplotlib")
            return
        
        os.makedirs(output_dir, exist_ok=True)
        parlays = self.history['parlays']
        
        if not parlays:
            print("⚠️  No data to visualize")
            return
        
        print(f"\n📊 Generating visualizations...")
        
        # Chart 1: Cumulative profit over time
        self._create_profit_chart(parlays, output_dir)
        
        # Chart 2: Win rate by tier
        self._create_tier_comparison(parlays, output_dir)
        
        # Chart 3: Confidence calibration
        self._create_calibration_chart(parlays, output_dir)
        
        # Chart 4: Market performance
        self._create_market_chart(parlays, output_dir)
        
        print(f"✅ Charts saved to {output_dir}/")
    
    def _create_profit_chart(self, parlays: List[Dict], output_dir: str) -> None:
        """Create cumulative profit over time chart"""
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates
        
        dates = []
        cumulative_profit = []
        running_total = 0.0
        
        for p in parlays:
            try:
                date = datetime.fromisoformat(p['date'])
                dates.append(date)
                running_total += p['profit']
                cumulative_profit.append(running_total)
            except:
                continue
        
        plt.figure(figsize=(12, 6))
        plt.plot(dates, cumulative_profit, linewidth=2, color='#2E86AB')
        plt.axhline(y=0, color='red', linestyle='--', alpha=0.5)
        plt.xlabel('Date')
        plt.ylabel('Cumulative Profit ($)')
        plt.title('Cumulative Profit Over Time')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        output_path = os.path.join(output_dir, 'cumulative_profit.png')
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"   ✅ Cumulative profit chart: {output_path}")
    
    def _create_tier_comparison(self, parlays: List[Dict], output_dir: str) -> None:
        """Create tier comparison bar chart"""
        import matplotlib.pyplot as plt
        
        # Calculate metrics by tier
        tiers = {}
        for p in parlays:
            tier = p['tier']
            if tier not in tiers:
                tiers[tier] = {'won': 0, 'total': 0, 'profit': 0.0}
            
            tiers[tier]['total'] += 1
            if p['won']:
                tiers[tier]['won'] += 1
            tiers[tier]['profit'] += p['profit']
        
        tier_names = list(tiers.keys())
        win_rates = [(tiers[t]['won'] / tiers[t]['total'] * 100) for t in tier_names]
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(tier_names, win_rates, color=['#A23B72', '#F18F01'])
        plt.xlabel('Tier')
        plt.ylabel('Win Rate (%)')
        plt.title('Win Rate by Tier')
        plt.ylim(0, 100)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}%', ha='center', va='bottom')
        
        plt.tight_layout()
        
        output_path = os.path.join(output_dir, 'tier_comparison.png')
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"   ✅ Tier comparison chart: {output_path}")
    
    def _create_calibration_chart(self, parlays: List[Dict], output_dir: str) -> None:
        """Create confidence calibration chart"""
        import matplotlib.pyplot as plt
        
        # Group by confidence buckets
        buckets = ['58-60%', '60-62%', '62-65%', '65%+']
        predicted = [59, 61, 63.5, 67]  # Midpoint of each bucket
        actual = []
        
        for bucket in buckets:
            bucket_legs = []
            for p in parlays:
                for leg in p['legs']:
                    conf = leg.get('confidence', 0)
                    hit = leg.get('hit', False)
                    
                    if bucket == '58-60%' and 58 <= conf < 60:
                        bucket_legs.append(hit)
                    elif bucket == '60-62%' and 60 <= conf < 62:
                        bucket_legs.append(hit)
                    elif bucket == '62-65%' and 62 <= conf < 65:
                        bucket_legs.append(hit)
                    elif bucket == '65%+' and conf >= 65:
                        bucket_legs.append(hit)
            
            if bucket_legs:
                actual.append(sum(bucket_legs) / len(bucket_legs) * 100)
            else:
                actual.append(0)
        
        plt.figure(figsize=(10, 6))
        plt.plot(predicted, predicted, 'r--', label='Perfect Calibration', linewidth=2)
        plt.scatter(predicted, actual, s=100, color='#2E86AB', label='Actual', zorder=5)
        plt.plot(predicted, actual, color='#2E86AB', linewidth=2, alpha=0.5)
        plt.xlabel('Predicted Confidence (%)')
        plt.ylabel('Actual Hit Rate (%)')
        plt.title('Confidence Calibration')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xlim(55, 70)
        plt.ylim(55, 70)
        plt.tight_layout()
        
        output_path = os.path.join(output_dir, 'calibration.png')
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"   ✅ Calibration chart: {output_path}")
    
    def _create_market_chart(self, parlays: List[Dict], output_dir: str) -> None:
        """Create market performance horizontal bar chart"""
        import matplotlib.pyplot as plt
        
        # Aggregate market stats
        market_stats: Dict[str, Dict[str, int]] = {}
        
        for p in parlays:
            for leg in p['legs']:
                market = leg.get('market', 'Unknown')
                hit = leg.get('hit', False)
                
                if market not in market_stats:
                    market_stats[market] = {'hit': 0, 'total': 0}
                
                market_stats[market]['total'] += 1
                if hit:
                    market_stats[market]['hit'] += 1
        
        # Get top 10 by volume
        sorted_markets = sorted(
            market_stats.items(),
            key=lambda x: x[1]['total'],
            reverse=True
        )[:10]
        
        markets = [m[0] for m in sorted_markets]
        hit_rates = [(m[1]['hit'] / m[1]['total'] * 100) for m in sorted_markets]
        
        plt.figure(figsize=(10, 8))
        bars = plt.barh(markets, hit_rates, color='#F18F01')
        plt.xlabel('Hit Rate (%)')
        plt.ylabel('Market')
        plt.title('Top 10 Markets by Volume')
        plt.xlim(0, 100)
        
        # Add value labels
        for i, bar in enumerate(bars):
            width = bar.get_width()
            total = sorted_markets[i][1]['total']
            plt.text(width, bar.get_y() + bar.get_height()/2.,
                    f'{width:.1f}% (n={total})', ha='left', va='center', fontsize=9)
        
        plt.tight_layout()
        
        output_path = os.path.join(output_dir, 'market_performance.png')
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"   ✅ Market performance chart: {output_path}")
    
    def export_to_csv(self, output_file: str = "deployment_results/performance_export.csv") -> None:
        """Export performance data to CSV for external analysis"""
        parlays = self.history['parlays']
        
        if not parlays:
            print("⚠️  No data to export")
            return
        
        # Flatten parlay data
        rows = []
        for p in parlays:
            row = {
                'date': p['date'],
                'name': p['name'],
                'tier': p['tier'],
                'stake': p['stake'],
                'odds': p['odds'],
                'won': p['won'],
                'payout': p['payout'],
                'profit': p['profit'],
                'legs_hit': p['legs_hit'],
                'legs_total': p['legs_total'],
                'leg_hit_rate': p['leg_hit_rate']
            }
            rows.append(row)
        
        df = pd.DataFrame(rows)
        df.to_csv(output_file, index=False)
        
        print(f"✅ Exported to {output_file}")


# Standalone test
if __name__ == "__main__":
    print("Testing Performance Dashboard...")
    
    dashboard = PerformanceDashboard()
    
    # Simulate some results
    print("\n📝 Logging sample results...")
    
    # High-confidence parlays
    dashboard.log_parlay_result(
        parlay_name="THE FORTRESS",
        stake=5.0,
        odds=6.5,
        won=True,
        legs=[
            {'player': 'Tez Johnson', 'market': 'Rushing Yards', 'confidence': 60.5, 'hit': True},
            {'player': 'Geno Smith', 'market': 'Passing Interceptions', 'confidence': 65.0, 'hit': True},
            {'player': 'Troy Franklin', 'market': 'Rushing Yards', 'confidence': 60.5, 'hit': True},
            {'player': 'Joe Flacco', 'market': 'Passing Interceptions', 'confidence': 65.0, 'hit': True}
        ],
        tier="high-confidence"
    )
    
    dashboard.log_parlay_result(
        parlay_name="MIXED EXCELLENCE",
        stake=3.5,
        odds=8.1,
        won=False,
        legs=[
            {'player': 'Deebo Samuel', 'market': 'Fantasy Points', 'confidence': 59.8, 'hit': True},
            {'player': 'Jakobi Meyers', 'market': 'Rushing Yards', 'confidence': 60.5, 'hit': False},
            {'player': 'Kendre Miller', 'market': 'Rushing Attempts', 'confidence': 58.5, 'hit': True},
            {'player': 'Jeremy McNichols', 'market': 'Rushing Attempts', 'confidence': 58.5, 'hit': False}
        ],
        tier="high-confidence"
    )
    
    # FLEX parlays
    dashboard.log_parlay_result(
        parlay_name="FLEX ELITE",
        stake=1.35,
        odds=6.8,
        won=True,
        legs=[
            {'player': 'Van Jefferson', 'market': 'Total Yards', 'confidence': 62.0, 'hit': True},
            {'player': 'Kyren Williams', 'market': 'Fantasy Points', 'confidence': 62.0, 'hit': True},
            {'player': 'Bam Knight', 'market': 'Receiving Yards', 'confidence': 62.0, 'hit': True},
            {'player': 'Cameron Ward', 'market': 'Rushing Yards', 'confidence': 62.0, 'hit': True}
        ],
        tier="FLEX-7"
    )
    
    dashboard.log_parlay_result(
        parlay_name="FLEX MOONSHOT",
        stake=1.0,
        odds=19.6,
        won=False,
        legs=[
            {'player': 'Rachaad White', 'market': 'Total Yards', 'confidence': 60.9, 'hit': False},
            {'player': 'C.J. Stroud', 'market': 'Rushing Yards', 'confidence': 60.9, 'hit': True},
            {'player': 'Courtland Sutton', 'market': 'Total Yards', 'confidence': 60.9, 'hit': True},
            {'player': 'Tua Tagovailoa', 'market': 'Passing Completions', 'confidence': 60.9, 'hit': True},
            {'player': 'Kyle Pitts', 'market': 'Receiving Yards', 'confidence': 60.9, 'hit': False},
            {'player': 'Keenan Allen', 'market': 'Fantasy Points', 'confidence': 60.9, 'hit': True}
        ],
        tier="FLEX-9"
    )
    
    # Generate report
    print("\n" + dashboard.generate_report())
    
    # Create visualizations
    dashboard.create_visualizations()
    
    # Export CSV
    dashboard.export_to_csv()
    
    print("\n✅ Test complete!")
