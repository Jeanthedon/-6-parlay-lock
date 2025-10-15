#!/usr/bin/env python3
"""
Fetch real NFL results from ESPN API and check our props
"""

import requests
import json
from datetime import datetime

def get_week_6_results():
    """Get NFL Week 6 results from ESPN"""
    
    print("\n🏈 FETCHING NFL WEEK 6 RESULTS (Oct 12-13, 2025)")
    print("=" * 80)
    
    # ESPN scoreboard API for NFL
    url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
    params = {
        "dates": "20251012-20251013",  # Yesterday's games
        "limit": 100
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        games = data.get('events', [])
        print(f"\n✅ Found {len(games)} games\n")
        
        all_stats = {}
        
        for game in games:
            comp = game.get('competitions', [{}])[0]
            competitors = comp.get('competitors', [])
            
            for team in competitors:
                team_name = team.get('team', {}).get('abbreviation', 'UNK')
                home_away = 'Home' if team.get('homeAway') == 'home' else 'Away'
                score = team.get('score', 0)
                
                # Get player stats if available
                stats_link = team.get('statistics', [])
                
                print(f"{team_name} ({home_away}): {score} points")
        
        return data
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def check_our_props(espn_data):
    """Check our parlay props against real results"""
    
    props_to_check = [
        {"player": "Travis Kelce", "stat": "receptions", "line": 6.5},
        {"player": "Josh Allen", "stat": "pass_yards", "line": 275.5},
        {"player": "Christian McCaffrey", "stat": "rush_yards", "line": 86.5},
        {"player": "Amon-Ra St. Brown", "stat": "receptions", "line": 7.5},
        {"player": "Tyreek Hill", "stat": "rec_yards", "line": 99.5},
        {"player": "Cooper Kupp", "stat": "receptions", "line": 8.5},
        {"player": "CeeDee Lamb", "stat": "rec_yards", "line": 88.5},
        {"player": "Patrick Mahomes", "stat": "pass_yards", "line": 285.5},
    ]
    
    print("\n" + "=" * 80)
    print("🎯 CHECKING OUR PROPS VS ACTUAL RESULTS")
    print("=" * 80)
    print("\nNote: ESPN API may not have detailed player stats immediately.")
    print("For detailed prop verification, we need:")
    print("  - NFL.com player stats")
    print("  - Fantasy data APIs")
    print("  - Or manual lookup on ESPN/Yahoo\n")
    
    for prop in props_to_check:
        print(f"❓ {prop['player']:20s} {prop['stat']:15s} OVER {prop['line']:6.1f}")
        print(f"   (Need to pull individual player stats)")
        print()


if __name__ == "__main__":
    data = get_week_6_results()
    if data:
        check_our_props(data)
        
    print("\n💡 TIP: For live prop tracking, integrate:")
    print("  - Sleeper API (fantasy stats)")
    print("  - Pro Football Reference")
    print("  - Or scrape ESPN player pages")
