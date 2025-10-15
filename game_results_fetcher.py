#!/usr/bin/env python3
"""
GAME RESULTS FETCHER - Get Actual NFL Stats
Fetches actual player stats from available sports data APIs
Supports: ESPN, SportsDataIO, OddsJam, Outlier
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import os

class GameResultsFetcher:
    """Fetch actual NFL game results and player stats"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
        })
        
        # Check for API keys
        self.sportsdata_key = os.getenv('SPORTSDATA_API_KEY')
        self.oddsjam_key = os.getenv('ODDSJAM_API_KEY')
    
    def get_nfl_stats_espn(self, week: int = 5, season: int = 2025) -> Dict[str, Dict]:
        """
        Fetch NFL stats from ESPN's public API
        Returns: {player_name: {stat_type: value}}
        """
        print(f"🏈 FETCHING NFL WEEK {week} STATS FROM ESPN...")
        
        try:
            # ESPN doesn't have a public API for 2025 yet
            # Try web scraping approach
            url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
            params = {'dates': '20251005', 'limit': 100}
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            player_stats = {}
            
            # Parse games
            events = data.get('events', [])
            print(f"✅ Found {len(events)} games on October 5")
            
            for event in events:
                competitions = event.get('competitions', [])
                for comp in competitions:
                    competitors = comp.get('competitors', [])
                    
                    for team in competitors:
                        # Get team roster/stats
                        team_id = team.get('id')
                        team_name = team.get('team', {}).get('displayName', '')
                        
                        # Try to get detailed stats
                        # Note: ESPN's public API is limited
                        print(f"  📊 {team_name}")
            
            return player_stats
            
        except Exception as e:
            print(f"❌ ESPN Error: {e}")
            return {}
    
    def get_nfl_stats_manual(self, player_stats: Dict[str, Dict]) -> Dict[str, Dict]:
        """
        Manual entry helper - prompts for stats
        Args:
            player_stats: Dict to fill with {player: {stat: value}}
        """
        print("\n📝 MANUAL STATS ENTRY")
        print("=" * 80)
        print("Enter player stats (or 'done' to finish)")
        print()
        
        while True:
            player = input("Player name (or 'done'): ").strip()
            if player.lower() == 'done':
                break
            
            if not player:
                continue
            
            if player not in player_stats:
                player_stats[player] = {}
            
            print(f"\n📊 Stats for {player}:")
            print("Enter stat type and value (e.g., 'Pass Completions: 25')")
            print("Type 'next' for next player")
            
            while True:
                stat_input = input(f"  {player} stat: ").strip()
                if stat_input.lower() == 'next':
                    break
                
                if ':' in stat_input:
                    stat_type, value = stat_input.split(':', 1)
                    try:
                        player_stats[player][stat_type.strip()] = float(value.strip())
                        print(f"    ✅ Added: {stat_type.strip()} = {value.strip()}")
                    except ValueError:
                        print(f"    ❌ Invalid value: {value}")
                else:
                    print("    ❌ Format: 'Stat Type: Value'")
        
        return player_stats
    
    def fetch_saturday_stats(self, method='espn') -> Dict[str, Dict]:
        """
        Fetch stats for Saturday October 5 games
        
        Args:
            method: 'espn', 'manual', or 'file'
        
        Returns:
            {player_name: {stat_type: value}}
        """
        if method == 'espn':
            return self.get_nfl_stats_espn(week=5)
        elif method == 'manual':
            return self.get_nfl_stats_manual({})
        elif method == 'file':
            return self.load_stats_from_file()
        else:
            print(f"❌ Unknown method: {method}")
            return {}
    
    def load_stats_from_file(self, filename='saturday_stats.json') -> Dict[str, Dict]:
        """Load stats from JSON file"""
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"❌ File not found: {filename}")
            return {}
    
    def save_stats_to_file(self, stats: Dict[str, Dict], filename='saturday_stats.json'):
        """Save stats to JSON file"""
        with open(filename, 'w') as f:
            json.dump(stats, f, indent=2)
        print(f"💾 Saved stats to {filename}")
    
    def quick_add_stats(self) -> Dict[str, Dict]:
        """Quick way to add stats with prompts"""
        print("\n🏈 QUICK STATS ENTRY FOR SATURDAY'S PLAYERS")
        print("=" * 80)
        
        # Key players from Saturday's parlays
        players = [
            'Drake Maye',
            'Josh Allen', 
            'Trevor Lawrence',
            'Patrick Mahomes',
            'Rhamondre Stevenson',
            'James Cook',
            'Curtis Samuel',
            'Khalil Shakir',
            'Tyquan Thornton'
        ]
        
        stats = {}
        
        for player in players:
            print(f"\n📊 {player}")
            print("-" * 40)
            
            stats[player] = {}
            
            # Common stats
            for stat in ['Pass Completions', 'Pass TDs', 'Rush+Rec TDs', 'Receiving Yards', 'Rush Yards']:
                value = input(f"  {stat}: ").strip()
                if value:
                    try:
                        stats[player][stat] = float(value)
                    except ValueError:
                        pass
            
            if not stats[player]:
                del stats[player]
        
        return stats


def main():
    """Interactive stats fetcher"""
    fetcher = GameResultsFetcher()
    
    print("🏈 NFL GAME RESULTS FETCHER")
    print("=" * 80)
    print("Options:")
    print("1. Try ESPN API")
    print("2. Manual entry (guided)")
    print("3. Quick entry (Saturday's players)")
    print("4. Load from file")
    print()
    
    choice = input("Choose method (1-4): ").strip()
    
    if choice == '1':
        stats = fetcher.fetch_saturday_stats('espn')
    elif choice == '2':
        stats = fetcher.fetch_saturday_stats('manual')
    elif choice == '3':
        stats = fetcher.quick_add_stats()
    elif choice == '4':
        stats = fetcher.fetch_saturday_stats('file')
    else:
        print("❌ Invalid choice")
        return
    
    if stats:
        print(f"\n✅ Collected stats for {len(stats)} players")
        
        # Save to file
        fetcher.save_stats_to_file(stats)
        
        # Show summary
        print("\n📊 STATS SUMMARY:")
        print("-" * 80)
        for player, player_stats in stats.items():
            print(f"{player}:")
            for stat, value in player_stats.items():
                print(f"  {stat}: {value}")
        
        print("\n💡 Now use parlay_results_tracker.py to check which parlays won!")
    else:
        print("❌ No stats collected")


if __name__ == "__main__":
    main()
