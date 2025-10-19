#!/usr/bin/env python3
"""
PARLAY RESULT LOGGER - Task 5 Integration
Quick CLI tool for logging parlay outcomes

Usage:
    python3 log_parlay_result.py <result_file> <parlay_name> <won/lost>
    
    Example:
    python3 log_parlay_result.py deployment_results/THE_BEST_approved_20251017_070721.json "THE FORTRESS" won
    python3 log_parlay_result.py deployment_results/THE_BEST_approved_20251017_070721.json "FLEX ELITE" lost

After logging all results:
    python3 log_parlay_result.py --report
    python3 log_parlay_result.py --charts
"""

import sys
import json
from typing import Dict, Any, List
from performance_dashboard import PerformanceDashboard


def extract_parlay_from_result_file(result_file: str, parlay_name: str) -> Dict[str, Any]:
    """
    Extract parlay details from result JSON file
    
    Args:
        result_file: Path to THE_BEST_approved_*.json file
        parlay_name: Name of parlay (e.g., "THE FORTRESS")
        
    Returns:
        Dictionary with parlay details
    """
    with open(result_file, 'r') as f:
        data = json.load(f)
    
    # Search in parlays list
    all_parlays = data.get('parlays', [])
    
    # Also check alternative structures
    if 'high_confidence_parlays' in data:
        all_parlays.extend(data['high_confidence_parlays'])
    if 'approved_parlays' in data:
        all_parlays.extend(data['approved_parlays'])
    if 'flex_parlays' in data:
        all_parlays.extend(data['flex_parlays'])
    
    # Find matching parlay
    for parlay in all_parlays:
        if parlay['name'] == parlay_name:
            return parlay
    
    raise ValueError(f"Parlay '{parlay_name}' not found in {result_file}")


def log_parlay(result_file: str, parlay_name: str, won: bool) -> None:
    """
    Log a parlay result
    
    Args:
        result_file: Path to THE_BEST_approved_*.json file
        parlay_name: Name of parlay
        won: True if won, False if lost
    """
    # Extract parlay details
    parlay = extract_parlay_from_result_file(result_file, parlay_name)
    
    # Determine tier
    tier = "FLEX" if "FLEX" in parlay_name else "high-confidence"
    
    # Calculate decimal odds
    if 'combined_odds' in parlay:
        # Old format with American odds
        american_odds = parlay['combined_odds']
        if american_odds > 0:
            decimal_odds = (american_odds / 100) + 1
        else:
            decimal_odds = (100 / abs(american_odds)) + 1
    elif 'combined_probability' in parlay:
        # New format with probability
        combined_prob = parlay['combined_probability']
        decimal_odds = 100.0 / combined_prob  # Convert probability to decimal odds
        american_odds = int((decimal_odds - 1) * 100) if decimal_odds >= 2 else int(-100 / (decimal_odds - 1))
    else:
        decimal_odds = 2.0
        american_odds = 100
    
    # Get legs
    legs = parlay.get('legs', [])
    
    # IMPORTANT: User needs to manually mark which legs hit
    # For now, we'll prompt for each leg
    print(f"\n📝 Logging result for: {parlay_name}")
    print(f"   Stake: ${parlay['stake']:.2f}")
    print(f"   Odds: {american_odds:+d}")
    print(f"   Result: {'WON ✅' if won else 'LOST ❌'}")
    print(f"\n   Please mark which legs hit:")
    
    updated_legs = []
    for i, leg in enumerate(legs, 1):
        player = leg['player']
        market = leg['market']
        line = leg['line']
        pred = leg['prediction']
        conf = leg.get('confidence', 60.0)
        
        print(f"\n   Leg {i}: {player} - {market} {pred}{line}")
        hit_input = input(f"   Did this leg HIT? (y/n): ").lower().strip()
        hit = hit_input == 'y'
        
        updated_legs.append({
            'player': player,
            'market': market,
            'line': line,
            'prediction': pred,
            'confidence': conf,
            'hit': hit
        })
    
    # Log to dashboard
    dashboard = PerformanceDashboard()
    dashboard.log_parlay_result(
        parlay_name=parlay_name,
        stake=parlay['stake'],
        odds=decimal_odds,
        won=won,
        legs=updated_legs,
        tier=tier
    )
    
    print(f"\n✅ Result logged successfully!")
    print(f"   Run 'python3 log_parlay_result.py --report' to see updated stats")


def show_report() -> None:
    """Display performance report"""
    dashboard = PerformanceDashboard()
    print(dashboard.generate_report())


def generate_charts() -> None:
    """Generate visualization charts"""
    dashboard = PerformanceDashboard()
    dashboard.create_visualizations()
    dashboard.export_to_csv()


def list_parlays(result_file: str) -> None:
    """List all parlays in a result file"""
    with open(result_file, 'r') as f:
        data = json.load(f)
    
    print(f"\n📋 Parlays in {result_file}:\n")
    
    # Get all parlays (unified structure)
    all_parlays = data.get('parlays', [])
    
    # Separate by tier
    high_conf = [p for p in all_parlays if 'FLEX' not in p.get('name', '')]
    flex = [p for p in all_parlays if 'FLEX' in p.get('name', '')]
    
    # High-confidence parlays
    if high_conf:
        print("🔥 HIGH-CONFIDENCE PARLAYS:")
        for p in high_conf:
            stake = p.get('stake', 0)
            legs = len(p.get('legs', []))
            
            # Calculate odds from probability
            if 'combined_probability' in p:
                prob = p['combined_probability']
                decimal = 100.0 / prob
                american = int((decimal - 1) * 100) if decimal >= 2 else int(-100 / (decimal - 1))
            else:
                american = p.get('combined_odds', 0)
            
            print(f"   • {p['name']}: ${stake:.2f} @ {american:+d} ({legs} legs)")
    
    # FLEX parlays
    if flex:
        print("\n💪 FLEX PARLAYS:")
        for p in flex:
            stake = p.get('stake', 0)
            legs = len(p.get('legs', []))
            
            # Calculate odds from probability
            if 'combined_probability' in p:
                prob = p['combined_probability']
                decimal = 100.0 / prob
                american = int((decimal - 1) * 100) if decimal >= 2 else int(-100 / (decimal - 1))
            else:
                american = p.get('combined_odds', 0)
            
            print(f"   • {p['name']}: ${stake:.2f} @ {american:+d} ({legs} legs)")
    
    print()


def main():
    """Main CLI handler"""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Log result:  python3 log_parlay_result.py <result_file> <parlay_name> <won/lost>")
        print("  List parlays: python3 log_parlay_result.py <result_file> --list")
        print("  View report: python3 log_parlay_result.py --report")
        print("  Generate charts: python3 log_parlay_result.py --charts")
        print()
        print("Examples:")
        print("  python3 log_parlay_result.py results.json \"THE FORTRESS\" won")
        print("  python3 log_parlay_result.py results.json --list")
        print("  python3 log_parlay_result.py --report")
        sys.exit(1)
    
    # Check for flag commands
    if sys.argv[1] == '--report':
        show_report()
        return
    
    if sys.argv[1] == '--charts':
        generate_charts()
        return
    
    # Parse arguments
    result_file = sys.argv[1]
    
    if len(sys.argv) == 3 and sys.argv[2] == '--list':
        list_parlays(result_file)
        return
    
    if len(sys.argv) < 4:
        print("❌ Error: Missing arguments")
        print("Usage: python3 log_parlay_result.py <result_file> <parlay_name> <won/lost>")
        sys.exit(1)
    
    parlay_name = sys.argv[2]
    result_str = sys.argv[3].lower()
    
    if result_str not in ['won', 'lost', 'w', 'l']:
        print("❌ Error: Result must be 'won' or 'lost'")
        sys.exit(1)
    
    won = result_str in ['won', 'w']
    
    try:
        log_parlay(result_file, parlay_name, won)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
