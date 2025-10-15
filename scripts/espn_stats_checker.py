#!/usr/bin/env python3
"""
Fetch detailed NFL player stats from ESPN API
Based on: https://github.com/pseudo-r/Public-ESPN-API
"""

import requests
import json
from typing import Dict, List, Optional

class ESPNStatsChecker:
    """Check NFL player stats using ESPN's public API"""
    
    def __init__(self):
        self.base_url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl"
    
    def get_scoreboard(self, date: str = "20251012") -> Dict:
        """Get NFL scoreboard for a specific date"""
        url = f"{self.base_url}/scoreboard"
        params = {"dates": date}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"❌ Error fetching scoreboard: {e}")
            return {}
    
    def get_game_stats(self, game_id: str) -> Dict:
        """Get detailed stats for a specific game"""
        url = f"{self.base_url}/summary"
        params = {"event": game_id}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"❌ Error fetching game {game_id}: {e}")
            return {}
    
    def extract_player_stats(self, game_data: Dict) -> Dict[str, Dict]:
        """Extract individual player stats from game data - IMPROVED VERSION"""
        player_stats = {}
        
        # Get box score if available
        boxscore = game_data.get('boxscore', {})
        players = boxscore.get('players', [])
        
        if not players:
            # Try alternate path for stats
            print(f"   ⚠️  No boxscore.players found, checking alternate paths...")
        
        for team_data in players:
            team_name = team_data.get('team', {}).get('displayName', 'Unknown')
            team_abbr = team_data.get('team', {}).get('abbreviation', 'UNK')
            stat_categories = team_data.get('statistics', [])
            
            for category in stat_categories:
                cat_name = category.get('name', '').lower()
                athletes = category.get('athletes', [])
                labels = category.get('labels', [])  # Get stat labels
                
                for athlete in athletes:
                    player_name = athlete.get('athlete', {}).get('displayName', '')
                    short_name = athlete.get('athlete', {}).get('shortName', '')
                    stats = athlete.get('stats', [])
                    
                    if not player_name:
                        continue
                    
                    if player_name not in player_stats:
                        player_stats[player_name] = {
                            'team': team_name,
                            'team_abbr': team_abbr,
                            'short_name': short_name,
                            'stats': {},
                            'raw_stats': {}
                        }
                    
                    # Map stats using labels if available (for debugging)
                    for i, value in enumerate(stats):
                        if i < len(labels):
                            label = labels[i].lower().replace('/', '_')
                            player_stats[player_name]['raw_stats'][f"{cat_name}_{label}"] = value
                    
                    # Parse stats array with better error handling
                    try:
                        if cat_name == 'passing' and len(stats) >= 2:
                            # Format: C/ATT, YDS, AVG, TD, INT
                            yds = stats[1].replace(',', '') if isinstance(stats[1], str) else stats[1]
                            player_stats[player_name]['stats']['pass_yards'] = float(yds)
                            
                        elif cat_name == 'rushing' and len(stats) >= 2:
                            # Format: CAR, YDS, AVG, TD, LONG
                            yds = stats[1].replace(',', '') if isinstance(stats[1], str) else stats[1]
                            player_stats[player_name]['stats']['rush_yards'] = float(yds)
                            
                        elif cat_name == 'receiving':
                            # Format: REC, YDS, AVG, TD, LONG or REC, TAR, YDS, AVG, TD
                            if len(stats) >= 1:
                                rec = stats[0].replace(',', '') if isinstance(stats[0], str) else stats[0]
                                player_stats[player_name]['stats']['receptions'] = float(rec)
                            if len(stats) >= 2:
                                # Check if stats[1] is targets or yards
                                # Usually: REC, YDS (2 items) or REC, TAR, YDS (3+ items)
                                yds_idx = 2 if len(stats) >= 3 else 1
                                yds = stats[yds_idx].replace(',', '') if isinstance(stats[yds_idx], str) else stats[yds_idx]
                                player_stats[player_name]['stats']['rec_yards'] = float(yds)
                                
                    except (ValueError, TypeError, AttributeError, IndexError) as e:
                        # Debug output for troubleshooting
                        if player_name in ['Tyreek Hill', 'Cooper Kupp', 'CeeDee Lamb']:
                            print(f"   ⚠️  Parse error for {player_name} {cat_name}: {stats} -> {e}")
        
        return player_stats
    
    def check_prop(self, player_name: str, stat_type: str, line: float, 
                   player_stats: Dict[str, Dict]) -> Optional[bool]:
        """Check if a prop hit"""
        if player_name not in player_stats:
            return None
        
        actual = player_stats[player_name]['stats'].get(stat_type)
        if actual is None:
            return None
        
        return actual > line


def check_our_parlays():
    """Check our parlay props against real results"""
    
    checker = ESPNStatsChecker()
    
    print("\n🏈 CHECKING SUNDAY OCTOBER 12, 2025 NFL PROPS")
    print("=" * 80)
    
    # Get scoreboard
    scoreboard = checker.get_scoreboard("20251012")
    events = scoreboard.get('events', [])
    
    print(f"\n✅ Found {len(events)} games\n")
    
    # Props to check
    props = [
        {"player": "Travis Kelce", "stat": "receptions", "line": 6.5, "team": "KC"},
        {"player": "Josh Allen", "stat": "pass_yards", "line": 275.5, "team": "BUF"},
        {"player": "Christian McCaffrey", "stat": "rush_yards", "line": 86.5, "team": "SF"},
        {"player": "Amon-Ra St. Brown", "stat": "receptions", "line": 7.5, "team": "DET"},
        {"player": "Tyreek Hill", "stat": "rec_yards", "line": 99.5, "team": "MIA"},
        {"player": "Cooper Kupp", "stat": "receptions", "line": 8.5, "team": "LAR"},
        {"player": "CeeDee Lamb", "stat": "rec_yards", "line": 88.5, "team": "DAL"},
        {"player": "Patrick Mahomes", "stat": "pass_yards", "line": 285.5, "team": "KC"},
    ]
    
    all_player_stats = {}
    
    # Fetch detailed stats for each game
    for event in events:
        game_id = event.get('id')
        competition = event.get('competitions', [{}])[0]
        competitors = competition.get('competitors', [])
        
        # Check if any of our players' teams are in this game
        teams_in_game = [c.get('team', {}).get('abbreviation', '') for c in competitors]
        relevant_teams = [p['team'] for p in props]
        
        if any(team in teams_in_game for team in relevant_teams):
            print(f"📊 Fetching stats for game: {' vs '.join(teams_in_game)}")
            game_data = checker.get_game_stats(game_id)
            player_stats = checker.extract_player_stats(game_data)
            all_player_stats.update(player_stats)
    
    # Check each prop
    print("\n" + "=" * 80)
    print("🎯 PROP RESULTS")
    print("=" * 80 + "\n")
    
    hits = 0
    misses = 0
    unknown = 0
    
    for prop in props:
        player = prop['player']
        stat = prop['stat']
        line = prop['line']
        
        result = checker.check_prop(player, stat, line, all_player_stats)
        
        if result is None:
            status = "❓ NO DATA"
            unknown += 1
            actual = "N/A"
        elif result:
            status = "✅ HIT"
            hits += 1
            actual = all_player_stats[player]['stats'].get(stat, 'N/A')
        else:
            status = "❌ MISS"
            misses += 1
            actual = all_player_stats[player]['stats'].get(stat, 'N/A')
        
        print(f"{status:12s} {player:20s} {stat:15s} OVER {line:6.1f} (Actual: {actual})")
    
    print("\n" + "=" * 80)
    print(f"📈 SUMMARY: {hits} HIT | {misses} MISS | {unknown} NO DATA")
    print("=" * 80)
    
    if hits + misses > 0:
        hit_rate = (hits / (hits + misses)) * 100
        print(f"\n🎯 Hit Rate: {hit_rate:.1f}%")
    
    return all_player_stats


if __name__ == "__main__":
    stats = check_our_parlays()
    
    print("\n💡 Full player stats available for analysis")
    print("   Run this after every NFL Sunday to track performance!")
