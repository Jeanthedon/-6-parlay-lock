#!/usr/bin/env python3
"""
PRIZEPICKS LIVE SCRAPER
Fetch real-time NFL props from PrizePicks public API
"""

import requests
import pandas as pd
from typing import List, Dict
from datetime import datetime


def fetch_prizepicks_nfl() -> pd.DataFrame:
    """
    Fetch live NFL props from PrizePicks public API
    
    Returns DataFrame with columns: player, market, line, confidence, team, prediction, game_id, stadium
    """
    
    print("\n🏈 Fetching live NFL props from PrizePicks...")
    
    try:
        # PrizePicks public API endpoint
        url = "https://api.prizepicks.com/projections"
        
        params = {
            "league_id": 7  # NFL = 7 on PrizePicks
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if 'data' not in data:
            print("❌ No data returned from PrizePicks")
            return pd.DataFrame()
        
        props = []
        
        # Parse projections
        projections = data.get('data', [])
        included = data.get('included', [])
        
        # Build lookup maps
        players = {}
        for item in included:
            if item.get('type') == 'new_player':
                player_id = item.get('id')
                players[player_id] = {
                    'name': item.get('attributes', {}).get('name'),
                    'team': item.get('attributes', {}).get('team')
                }
        
        print(f"   Found {len(projections)} projections, {len(players)} players")
        
        for proj in projections:
            attrs = proj.get('attributes', {})
            relationships = proj.get('relationships', {})
            
            # Get player info
            player_rel = relationships.get('new_player', {}).get('data', {})
            player_id = player_rel.get('id')
            
            if not player_id or player_id not in players:
                continue
            
            player_info = players[player_id]
            
            # Map PrizePicks stat types to our format
            stat_type = attrs.get('stat_type', '').lower()
            stat_map = {
                'passing_yards': 'pass_yards',
                'rushing_yards': 'rush_yards',
                'receiving_yards': 'rec_yards',
                'receptions': 'receptions',
                'passing_tds': 'pass_tds',
                'rushing_tds': 'rush_tds',
                'receiving_tds': 'rec_tds',
                'passing_attempts': 'pass_attempts',
                'rushing_attempts': 'rush_attempts',
                'completions': 'completions',
                'interceptions': 'interceptions',
                'fantasy_points': 'fantasy_points'
            }
            
            market = stat_map.get(stat_type, stat_type)
            
            if not market:
                continue
            
            # Get line value
            line_score = attrs.get('line_score')
            
            if line_score is None:
                continue
            
            # Default confidence (we'll enhance this with Venice later)
            # For now, use a base confidence that varies by prop type
            confidence_base = {
                'pass_yards': 72,
                'rush_yards': 70,
                'rec_yards': 71,
                'receptions': 74,
                'pass_tds': 68,
                'rush_tds': 65,
                'rec_tds': 65
            }
            
            confidence = confidence_base.get(market, 70)
            
            prop = {
                'player': player_info['name'],
                'market': market,
                'line': float(line_score),
                'confidence': confidence,
                'team': player_info['team'] or 'N/A',
                'prediction': 'OVER',  # Default to OVER
                'game_id': f"NFL-{datetime.now().strftime('%Y%m%d')}",
                'stadium': ''
            }
            
            props.append(prop)
        
        df = pd.DataFrame(props)
        
        if df.empty:
            print("❌ No props parsed from PrizePicks")
            return df
        
        print(f"✅ Fetched {len(df)} live NFL props from PrizePicks")
        print(f"   Markets: {df['market'].unique().tolist()}")
        print(f"   Teams: {df['team'].unique().tolist()[:10]}...")
        
        return df
    
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching from PrizePicks: {e}")
        return pd.DataFrame()
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return pd.DataFrame()


def save_live_props(df: pd.DataFrame, output_file: str = "data/nfl_props_live.csv"):
    """Save live props to CSV"""
    if df.empty:
        print("⚠️  No props to save")
        return
    
    df.to_csv(output_file, index=False)
    print(f"💾 Saved {len(df)} props to {output_file}")


if __name__ == "__main__":
    # Test the scraper
    df = fetch_prizepicks_nfl()
    
    if not df.empty:
        print("\n📊 Sample props:")
        print(df.head(10).to_string())
        
        # Save to file
        save_live_props(df)
        
        print("\n✅ Live props ready!")
        print("Run: python3 scripts/fetch_nfl_and_build.py")
    else:
        print("\n❌ Failed to fetch live props")
