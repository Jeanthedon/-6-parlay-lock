#!/usr/bin/env python3
"""
Debug ESPN API to see what data structure we're getting
"""

import requests
import json

def debug_game(game_id):
    """Debug a specific game's data structure"""
    url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary"
    params = {"event": game_id}
    
    response = requests.get(url, params=params, timeout=10)
    data = response.json()
    
    # Save to file for inspection
    with open(f'debug_game_{game_id}.json', 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"\n📋 Game {game_id} data structure:")
    print(f"   Keys: {list(data.keys())}")
    
    boxscore = data.get('boxscore', {})
    print(f"\n   Boxscore keys: {list(boxscore.keys())}")
    
    players = boxscore.get('players', [])
    print(f"   Number of team data: {len(players)}")
    
    for i, team_data in enumerate(players):
        team_name = team_data.get('team', {}).get('displayName', 'Unknown')
        print(f"\n   Team {i+1}: {team_name}")
        
        stats = team_data.get('statistics', [])
        for stat_cat in stats:
            cat_name = stat_cat.get('name', '')
            athletes = stat_cat.get('athletes', [])
            labels = stat_cat.get('labels', [])
            
            print(f"      {cat_name}: {len(athletes)} players, labels: {labels}")
            
            # Show first player as example
            if athletes:
                first = athletes[0]
                player_name = first.get('athlete', {}).get('displayName', '')
                player_stats = first.get('stats', [])
                print(f"         Example: {player_name} -> {player_stats}")

# Get a game with Hill, Kupp, or Lamb
scoreboard = requests.get("https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", 
                         params={"dates": "20251012"}, timeout=10).json()

events = scoreboard.get('events', [])
print(f"🔍 Debugging ESPN API Data Structure\n")
print(f"Found {len(events)} games on Oct 12")

# Find MIA game (Tyreek Hill)
for event in events[:5]:  # Check first 5 games
    comp = event.get('competitions', [{}])[0]
    competitors = comp.get('competitors', [])
    teams = [c.get('team', {}).get('abbreviation', '') for c in competitors]
    game_id = event.get('id')
    
    print(f"\n{' vs '.join(teams)} (ID: {game_id})")
    
    if 'MIA' in teams or 'LAR' in teams or 'DAL' in teams:
        debug_game(game_id)
        break
