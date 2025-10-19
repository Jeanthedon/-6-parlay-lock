#!/usr/bin/env python3
"""
REAL PrizePicks Scraper - October 16, 2025
Gets actual live props from PrizePicks API
"""

import requests
import pandas as pd
import json
from datetime import datetime
from typing import List, Dict

class RealPrizePicksScraper:
    """Scrape real live props from PrizePicks"""
    
    def __init__(self):
        self.session = requests.Session()
        # Updated headers that work with PrizePicks
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'en-US,en;q=0.9',
            'Origin': 'https://app.prizepicks.com',
            'Referer': 'https://app.prizepicks.com/',
        })
        
        # PrizePicks API endpoints (try multiple)
        self.endpoints = [
            'https://api.prizepicks.com/projections',
            'https://partner-api.prizepicks.com/projections',
            'https://api.prizepicks.com/v2/projections',
        ]
        
        # NFL league ID
        self.nfl_league_id = 7
    
    def fetch_nfl_props(self) -> pd.DataFrame:
        """Fetch real NFL props from PrizePicks"""
        
        print("🏈 Fetching REAL NFL props from PrizePicks...")
        print("=" * 60)
        
        # Try different endpoint combinations
        attempts = [
            {'url': self.endpoints[0], 'params': {'league_id': self.nfl_league_id}},
            {'url': self.endpoints[1], 'params': {'league_id': self.nfl_league_id}},
            {'url': self.endpoints[2], 'params': {'sport': 'nfl'}},
            {'url': f'{self.endpoints[0]}?league_id={self.nfl_league_id}', 'params': {}},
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
                        print(f"✅ Successfully parsed {nfl_count} NFL props (skipped {skipped_count} non-NFL props)")
        return props
                        return props
                    else:
                        print("⚠️  Got 200 but no props parsed")
                        
                elif response.status_code == 403:
                    print("❌ 403 Forbidden - API blocking us")
                    
                else:
                    print(f"❌ Status {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Error: {str(e)[:100]}")
        
        # If all attempts fail
        print("\n" + "=" * 60)
        print("⚠️  ALL API ATTEMPTS FAILED")
        print("\n💡 SOLUTION: Manual entry required")
        print("=" * 60)
        
        return self._show_manual_entry_instructions()
    
    def _parse_prizepicks_response(self, data: Dict) -> pd.DataFrame:
        """Parse PrizePicks JSON response"""
        
        props = []
        
        # PrizePicks structure: {data: [...], included: [...]}
        projections = data.get('data', [])
        included = data.get('included', [])
        
        if not projections:
            return pd.DataFrame()
        
        # Build lookup for players and stats
        players_map = {}
        stats_map = {}
        games_map = {}
        leagues_map = {}
        
        for item in included:
            item_type = item.get('type', '')
            item_id = item.get('id', '')
            
            if item_type == 'new_player':
                players_map[item_id] = item.get('attributes', {})
            elif item_type == 'stat_type':
                stats_map[item_id] = item.get('attributes', {})
            elif item_type == 'game':
                games_map[item_id] = item.get('attributes', {})
            elif item_type == 'league':
                leagues_map[item_id] = item.get('attributes', {})
        
        # Parse projections
        nfl_count = 0
        skipped_count = 0
        
        for proj in projections:
            try:
                attrs = proj.get('attributes', {})
                relationships = proj.get('relationships', {})
                
                # Get league info to filter for NFL only
                league_data = relationships.get('league', {}).get('data', {})
                league_id = league_data.get('id', '')
                league_info = leagues_map.get(league_id, {})
                league_name = league_info.get('name', '')
                
                # SKIP if not NFL
                if league_name.upper() != 'NFL':
                    skipped_count += 1
                    continue
                
                nfl_count += 1
                
                # Get player ID
                player_data = relationships.get('new_player', {}).get('data', {})
                player_id = player_data.get('id', '')
                player_info = players_map.get(player_id, {})
                
                # Get stat type
                stat_data = relationships.get('stat_type', {}).get('data', {})
                stat_id = stat_data.get('id', '')
                stat_info = stats_map.get(stat_id, {})
                
                # Get game info
                game_data = relationships.get('game', {}).get('data', {})
                game_id = game_data.get('id', '')
                game_info = games_map.get(game_id, {})
                
                # Extract values
                player_name = player_info.get('display_name', 'Unknown')
                team = player_info.get('team', 'UNK')
                stat_type = stat_info.get('name', 'Unknown')
                line_score = float(attrs.get('line_score', 0))
                
                # Game date
                game_date = game_info.get('start_time', '')
                if game_date:
                    game_date_obj = datetime.fromisoformat(game_date.replace('Z', '+00:00'))
                    game_id_str = f"NFL-{game_date_obj.strftime('%Y%m%d')}"
                else:
                    game_id_str = "NFL-20251020"
                
                # Normalize stat type to our format
                market = self._normalize_stat_type(stat_type)
                
                # PrizePicks default: set to 70%, system will adjust
                confidence = 70
                
                # Default to OVER (system will balance)
                prediction = 'OVER'
                
                props.append({
                    'player': player_name,
                    'market': market,
                    'line': line_score,
                    'confidence': confidence,
                    'team': team,
                    'game_id': game_id_str,
                    'prediction': prediction
                })
                
            except Exception as e:
                print(f"  ⚠️  Error parsing prop: {str(e)[:50]}")
                continue
        
        return pd.DataFrame(props)
    
    def _normalize_stat_type(self, stat_type: str) -> str:
        """Normalize PrizePicks stat names to our format"""
        
        mapping = {
            'Passing Yards': 'pass yards',
            'Passing TDs': 'pass tds',
            'Rushing Yards': 'rush yards',
            'Rushing TDs': 'rush tds',
            'Receiving Yards': 'receiving yards',
            'Receiving TDs': 'receiving tds',
            'Receptions': 'receptions',
            'Pass+Rush Yds': 'pass+rush yds',
            'Rush+Rec Yds': 'rush+rec yds',
            'Passing Attempts': 'pass attempts',
            'Completions': 'completions',
            'Fantasy Score': 'fantasy score',
            'Tackles+Ast': 'tackles+ast',
            'Sacks': 'sacks',
            'Interceptions': 'interceptions'
        }
        
        return mapping.get(stat_type, stat_type.lower())
    
    def _show_manual_entry_instructions(self) -> pd.DataFrame:
        """Show instructions for manual entry"""
        
        print("\n" + "=" * 60)
        print("📋 MANUAL ENTRY INSTRUCTIONS")
        print("=" * 60)
        print("\n1. Open PrizePicks app/website")
        print("2. Go to NFL section")
        print("3. Find Week 7 props (Oct 19-20 games)")
        print("4. Copy props you want to bet")
        print("\n5. Paste them here in this format:")
        print("   Travis Kelce, receptions, 4.5")
        print("   Patrick Mahomes, pass yards, 265.5")
        print("   Christian McCaffrey, rush yards, 75.5")
        print("\n6. I'll format them for the system")
        print("\nOr edit: data/MANUAL_PROPS_ENTRY.csv")
        print("=" * 60)
        
        return pd.DataFrame()
    
    def save_props(self, df: pd.DataFrame, output_path: str = "data/nfl_props.csv"):
        """Save props to CSV"""
        
        if len(df) == 0:
            print("\n❌ No props to save")
            return False
        
        # Sort by confidence
        df = df.sort_values('confidence', ascending=False)
        
        # Save
        df.to_csv(output_path, index=False)
        print(f"\n✅ Saved {len(df)} REAL props to {output_path}")
        
        # Show sample
        print("\n📊 Sample props:")
        print(df[['player', 'market', 'line', 'team']].head(10).to_string(index=False))
        
        return True


def main():
    """Main execution"""
    print("\n" + "=" * 60)
    print("🏈 REAL PRIZEPICKS SCRAPER")
    print(f"📅 {datetime.now().strftime('%B %d, %Y - %I:%M %p')}")
    print("=" * 60)
    
    scraper = RealPrizePicksScraper()
    props_df = scraper.fetch_nfl_props()
    
    if len(props_df) > 0:
        success = scraper.save_props(props_df, "data/nfl_props.csv")
        
        if success:
            print("\n✅ READY TO RUN THE BEST SYSTEM!")
            print("\nNext step:")
            print("  python3 run_the_best_system.py")
    else:
        print("\n💡 ALTERNATIVE: Manual entry")
        print("\nTell me props you see on PrizePicks like:")
        print("  'Travis Kelce receptions 4.5'")
        print("  'Patrick Mahomes pass yards 265.5'")
        print("\nAnd I'll create the CSV for you!")


if __name__ == "__main__":
    main()
