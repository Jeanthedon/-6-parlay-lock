"""
Real PrizePicks Scraper - Gets LIVE NFL props from PrizePicks API
"""
import requests
import pandas as pd
import json
from typing import Dict, List
from datetime import datetime

class RealPrizePicksScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json',
        })
    
    def fetch_nfl_props(self) -> pd.DataFrame:
        """Fetch NFL props from PrizePicks API"""
        
        print("=" * 60)
        print("🏈 FETCHING LIVE NFL PROPS FROM PRIZEPICKS")
        print("=" * 60)
        
        # Try multiple API endpoints
        attempts = [
            {
                'url': 'https://partner-api.prizepicks.com/projections',
                'params': {'league_id': 9, 'per_page': 1000}  # 9 = NFL (not 7!)
            },
            {
                'url': 'https://api.prizepicks.com/projections',
                'params': {'league_id': 9, 'per_page': 1000}
            },
            {
                'url': 'https://partner-api.prizepicks.com/projections',
                'params': {'per_page': 1000}  # All leagues, filter later
            }
        ]
        
        for idx, attempt in enumerate(attempts, 1):
            try:
                print(f"\nAttempt {idx}: {attempt['url']}")
                
                response = self.session.get(
                    attempt['url'],
                    params=attempt['params'],
                    timeout=15
                )
                
                print(f"Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    props = self._parse_prizepicks_response(data)
                    
                    if len(props) > 0:
                        return props
                    else:
                        print("⚠️  Got 200 but no NFL props found")
                
                elif response.status_code == 403:
                    print("❌ 403 Forbidden - API blocking us")
                
                else:
                    print(f"❌ Status {response.status_code}")
                
            except Exception as e:
                print(f"❌ Error: {str(e)[:100]}")
        
        # If all attempts fail
        print("\n" + "=" * 60)
        print("⚠️  ALL API ATTEMPTS FAILED")
        print("=" * 60)
        return pd.DataFrame()
    
    def _parse_prizepicks_response(self, data: Dict) -> pd.DataFrame:
        """Parse PrizePicks JSON response - FILTER FOR NFL ONLY"""
        
        props = []
        
        # Build lookup maps from 'included' array
        included = data.get('included', [])
        
        players_map = {}
        stats_map = {}
        games_map = {}
        leagues_map = {}
        
        for item in included:
            item_type = item.get('type', '')
            item_id = item.get('id', '')
            attrs = item.get('attributes', {})
            
            if item_type == 'new_player':
                players_map[item_id] = attrs
            elif item_type == 'stat_type':
                stats_map[item_id] = attrs
            elif item_type == 'game':
                games_map[item_id] = attrs
            elif item_type == 'league':
                leagues_map[item_id] = attrs
        
        # Parse projections - FILTER FOR NFL ONLY
        projections = data.get('data', [])
        nfl_count = 0
        skipped_count = 0
        leagues_seen = {}
        
        for proj in projections:
            try:
                attrs = proj.get('attributes', {})
                relationships = proj.get('relationships', {})
                
                # Get league info to filter for NFL
                league_data = relationships.get('league', {}).get('data', {})
                league_id = league_data.get('id', '')
                league_info = leagues_map.get(league_id, {})
                league_name = league_info.get('name', '')
                
                # Track what leagues we're seeing
                if league_name not in leagues_seen:
                    leagues_seen[league_name] = 0
                leagues_seen[league_name] += 1
                
                # CRITICAL: SKIP if not NFL
                if league_name.upper() != 'NFL':
                    skipped_count += 1
                    continue
                
                nfl_count += 1
                
                # Get player info
                player_data = relationships.get('new_player', {}).get('data', {})
                player_id = player_data.get('id', '')
                player_info = players_map.get(player_id, {})
                player_name = player_info.get('name', 'UNKNOWN')  # Use 'name' not 'display_name'
                
                # Get stat type (market)
                stat_data = relationships.get('stat_type', {}).get('data', {})
                stat_id = stat_data.get('id', '')
                stat_info = stats_map.get(stat_id, {})
                market = stat_info.get('name', 'UNKNOWN')  # Use 'name' not 'stat_type'
                
                # Get game info
                game_data = relationships.get('game', {}).get('data', {})
                game_id = game_data.get('id', '')
                game_info = games_map.get(game_id, {})
                
                # Get line and prediction
                line_score = attrs.get('line_score', 0)
                
                # PrizePicks doesn't give OVER/UNDER directly
                # We'll default to OVER (system handles both)
                prediction = "OVER"
                
                # Extract team (from player position or game)
                team = player_info.get('team', 'UNK')
                
                # Game ID format - use start_time from game
                start_time = game_info.get('start_time', 'UNKNOWN')
                game_date = start_time[:10] if start_time != 'UNKNOWN' else 'UNKNOWN'
                game_id_str = f"NFL-{game_date}"
                
                props.append({
                    'player': player_name,
                    'market': market,
                    'line': line_score,
                    'confidence': 70.0,  # Base confidence, system will adjust
                    'team': team,
                    'game_id': game_id_str,
                    'prediction': prediction
                })
                
            except Exception as e:
                print(f"⚠️  Skipping projection: {str(e)[:50]}")
                continue
        
        print(f"\n✅ Found {nfl_count} NFL props (skipped {skipped_count} non-NFL props)")
        print(f"Leagues in this batch: {list(leagues_seen.keys())[:10]}")
        
        df = pd.DataFrame(props)
        return df
    
    def save_to_csv(self, props: pd.DataFrame, filepath: str = 'data/nfl_props.csv'):
        """Save props to CSV file"""
        
        if len(props) == 0:
            print("❌ No props to save")
            return False
        
        try:
            props.to_csv(filepath, index=False)
            print(f"\n✅ Saved {len(props)} NFL props to {filepath}")
            return True
        except Exception as e:
            print(f"❌ Error saving: {str(e)}")
            return False

def main():
    """Main execution"""
    
    scraper = RealPrizePicksScraper()
    
    # Fetch NFL props
    props = scraper.fetch_nfl_props()
    
    # Save to CSV
    if len(props) > 0:
        scraper.save_to_csv(props)
        
        # Show sample
        print("\n" + "=" * 60)
        print("SAMPLE NFL PROPS (first 10):")
        print("=" * 60)
        print(props[['player', 'market', 'line', 'team']].head(10).to_string(index=False))
    else:
        print("\n❌ No NFL props retrieved")
        print("💡 Try checking PrizePicks website to see if NFL props are available")

if __name__ == "__main__":
    main()
