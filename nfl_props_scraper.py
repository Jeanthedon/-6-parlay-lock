#!/usr/bin/env python3
"""
NFL Props Data Scraper
Fetches fresh NFL player props from multiple sources

Supports:
- The Odds API (Recommended - professional, requires API key)
- PrizePicks (No API key needed)
- Manual CSV update helper

Usage:
    python3 nfl_props_scraper.py --source odds-api
    python3 nfl_props_scraper.py --source prizepicks
    python3 nfl_props_scraper.py --source manual
"""

import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Any, Optional
import argparse

# Check for required packages
try:
    import requests
    import pandas as pd
except ImportError:
    print("❌ Missing required packages!")
    print("Install with: pip install requests pandas")
    sys.exit(1)

class NFLPropsScraper:
    """Multi-source NFL props scraper"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('ODDS_API_KEY')
        self.base_dir = "/Volumes/Million Plug/6 parlay lock "
        self.output_file = os.path.join(self.base_dir, "data/nfl_props.csv")
        self.cache_file = os.path.join(self.base_dir, "data/props_cache.json")
        
    def fetch_from_odds_api(self) -> List[Dict[str, Any]]:
        """
        Fetch from The Odds API (https://the-odds-api.com/)
        
        Requires: ODDS_API_KEY environment variable
        Free tier: 500 requests/month
        """
        if not self.api_key:
            print("❌ ODDS_API_KEY not found!")
            print("\n📝 To set up The Odds API:")
            print("1. Sign up at https://the-odds-api.com/")
            print("2. Get your API key (500 free requests/month)")
            print("3. Set environment variable:")
            print("   export ODDS_API_KEY='your-key-here'")
            print("   # Or add to ~/.zshrc for persistence")
            return []
        
        print("🔍 Fetching from The Odds API...")
        print(f"   API Key: ...{self.api_key[-8:]}")
        
        props = []
        
        # Markets to fetch
        markets = [
            'player_pass_tds',
            'player_pass_yds',
            'player_rush_yds',
            'player_receptions',
            'player_reception_yds',
        ]
        
        for market in markets:
            try:
                url = f"https://api.the-odds-api.com/v4/sports/americanfootball_nfl/events"
                params = {
                    'apiKey': self.api_key,
                    'markets': market,
                    'regions': 'us',
                    'oddsFormat': 'decimal'
                }
                
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                
                data = response.json()
                print(f"   ✅ Fetched {len(data)} games for {market}")
                
                # Parse props from response
                for game in data:
                    game_props = self._parse_odds_api_game(game, market)
                    props.extend(game_props)
                    
            except requests.exceptions.RequestException as e:
                print(f"   ⚠️ Failed to fetch {market}: {e}")
                continue
        
        print(f"\n✅ Total props fetched: {len(props)}")
        return props
    
    def _parse_odds_api_game(self, game: Dict, market: str) -> List[Dict]:
        """Parse game data from Odds API"""
        props = []
        
        game_id = game.get('id', 'unknown')
        home_team = game.get('home_team', '')
        away_team = game.get('away_team', '')
        
        # Get bookmakers data
        bookmakers = game.get('bookmakers', [])
        
        for bookmaker in bookmakers:
            markets_data = bookmaker.get('markets', [])
            
            for market_data in markets_data:
                if market_data.get('key') != market:
                    continue
                
                outcomes = market_data.get('outcomes', [])
                
                for outcome in outcomes:
                    player_name = outcome.get('description', '').split(' (')[0]
                    line = outcome.get('point')
                    price = outcome.get('price', 2.0)  # Decimal odds
                    
                    # Determine team (basic heuristic)
                    team = home_team[:3].upper() if 'home' in outcome.get('description', '').lower() else away_team[:3].upper()
                    
                    # Convert market name
                    market_name = self._convert_market_name(market)
                    
                    # Estimate confidence from odds
                    confidence = self._odds_to_confidence(price)
                    
                    props.append({
                        'player': player_name,
                        'market': market_name,
                        'line': line,
                        'confidence': confidence,
                        'team': team,
                        'game_id': f"NFL-{game_id}",
                        'prediction': 'OVER'  # Default, will be balanced by system
                    })
        
        return props
    
    def _convert_market_name(self, api_market: str) -> str:
        """Convert API market name to system format"""
        conversions = {
            'player_pass_tds': 'pass tds',
            'player_pass_yds': 'pass yards',
            'player_rush_yds': 'rush yards',
            'player_receptions': 'receptions',
            'player_reception_yds': 'receiving yards',
        }
        return conversions.get(api_market, api_market.replace('_', ' '))
    
    def _odds_to_confidence(self, decimal_odds: float) -> int:
        """
        Convert decimal odds to confidence percentage
        
        Decimal 2.0 = 50% implied probability
        Decimal 1.5 = 66.7% implied probability
        """
        implied_prob = (1 / decimal_odds) * 100
        # Adjust for vigorish and add conservative buffer
        confidence = max(55, min(85, implied_prob * 0.95))
        return int(confidence)
    
    def fetch_from_prizepicks(self) -> List[Dict[str, Any]]:
        """
        Fetch from PrizePicks (web scraping)
        
        Note: PrizePicks doesn't have an official API
        This uses their public data endpoints
        """
        print("🔍 Fetching from PrizePicks...")
        
        props = []
        
        try:
            # PrizePicks public API endpoint
            url = "https://api.prizepicks.com/projections"
            params = {
                'league_id': 7  # NFL league ID
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            projections = data.get('data', [])
            
            print(f"   ✅ Fetched {len(projections)} PrizePicks projections")
            
            for proj in projections:
                attributes = proj.get('attributes', {})
                
                player_name = attributes.get('name', '')
                stat_type = attributes.get('stat_type', '')
                line = attributes.get('line_score')
                
                # Get player info from included data
                relationships = proj.get('relationships', {})
                new_player = relationships.get('new_player', {}).get('data', {})
                player_id = new_player.get('id')
                
                # Extract team from included players data
                team = self._extract_team_from_included(data, player_id)
                
                # Convert stat type to market name
                market = self._convert_prizepicks_stat(stat_type)
                
                # Default confidence (will be adjusted by main system)
                confidence = 70
                
                props.append({
                    'player': player_name,
                    'market': market,
                    'line': line,
                    'confidence': confidence,
                    'team': team or 'UNK',
                    'game_id': f"NFL-{datetime.now().strftime('%Y%m%d')}",
                    'prediction': 'OVER'
                })
            
            print(f"\n✅ Total props fetched: {len(props)}")
            
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Failed to fetch from PrizePicks: {e}")
        
        return props
    
    def _extract_team_from_included(self, data: Dict, player_id: str) -> Optional[str]:
        """Extract team from included players data"""
        included = data.get('included', [])
        
        for item in included:
            if item.get('type') == 'new_player' and item.get('id') == player_id:
                attrs = item.get('attributes', {})
                team = attrs.get('team', '')
                return team[:3].upper() if team else None
        
        return None
    
    def _convert_prizepicks_stat(self, stat_type: str) -> str:
        """Convert PrizePicks stat type to system format"""
        conversions = {
            'Passing Yards': 'pass yards',
            'Passing TDs': 'pass tds',
            'Rushing Yards': 'rush yards',
            'Receptions': 'receptions',
            'Receiving Yards': 'receiving yards',
            'Pass+Rush Yds': 'pass+rush yds',
            'Rush+Rec Yds': 'rush+rec yds',
            'Fantasy Score': 'fantasy score',
        }
        return conversions.get(stat_type, stat_type.lower())
    
    def manual_entry_helper(self):
        """Helper for manual CSV entry"""
        print("\n" + "="*70)
        print("📝 MANUAL ENTRY HELPER")
        print("="*70)
        print("\nRequired CSV format:")
        print("player,market,line,confidence,team,game_id,prediction")
        print("\nExample:")
        print("Travis Kelce,receptions,4.5,75,KC,NFL-20251020,OVER")
        print("Patrick Mahomes,pass yards,285.5,80,KC,NFL-20251020,OVER")
        print("")
        
        print("📋 Common Markets:")
        markets = [
            "receptions", "receiving yards", "longest reception",
            "rush yards", "rush attempts", "longest rush",
            "pass yards", "pass tds", "pass completions",
            "pass+rush yds", "rush+rec yds", "fantasy score",
            "tackles+ast", "sacks", "fg made"
        ]
        for i, market in enumerate(markets, 1):
            print(f"  {i}. {market}")
        
        print("\n" + "="*70)
        print("INSTRUCTIONS:")
        print("="*70)
        print("1. Open your sportsbook (DraftKings, FanDuel, etc.)")
        print("2. Navigate to NFL Player Props")
        print("3. For each prop, add a line to your CSV:")
        print("")
        print("   Format: player,market,line,confidence,team,game_id,prediction")
        print("")
        print("4. Save to: data/nfl_props.csv")
        print("5. Run system: python3 GitHub/optimized_6_parlay_system.py")
        print("")
        print("💡 TIP: Start with 20-30 high-quality props")
        print("💡 TIP: Use confidence 70-80 for most props")
        print("💡 TIP: game_id format: NFL-YYYYMMDD (e.g., NFL-20251020)")
        print("="*70)
        
        # Check if file exists
        if os.path.exists(self.output_file):
            df = pd.read_csv(self.output_file)
            print(f"\n✅ Current CSV has {len(df)} props")
            print(f"   Last modified: {datetime.fromtimestamp(os.path.getmtime(self.output_file))}")
            print("\nFirst 3 props:")
            print(df.head(3).to_string(index=False))
        else:
            print("\n⚠️ No CSV file found at data/nfl_props.csv")
            print("   Create it with the format above!")
    
    def save_props(self, props: List[Dict[str, Any]]):
        """Save props to CSV file"""
        if not props:
            print("⚠️ No props to save!")
            return
        
        # Convert to DataFrame
        df = pd.DataFrame(props)
        
        # Ensure required columns
        required_cols = ['player', 'market', 'line', 'confidence', 'team', 'game_id', 'prediction']
        for col in required_cols:
            if col not in df.columns:
                df[col] = 'OVER' if col == 'prediction' else ''
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['player', 'market', 'line'])
        
        # Sort by confidence descending
        df = df.sort_values('confidence', ascending=False)
        
        # Save to CSV
        os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
        df.to_csv(self.output_file, index=False)
        
        print(f"\n✅ Saved {len(df)} props to {self.output_file}")
        
        # Save cache for debugging
        with open(self.cache_file, 'w') as f:
            json.dump(props, f, indent=2)
        
        print(f"✅ Cached raw data to {self.cache_file}")
        
        # Show summary
        print("\n📊 Summary:")
        print(f"   Total props: {len(df)}")
        print(f"   Unique players: {df['player'].nunique()}")
        print(f"   Unique markets: {df['market'].nunique()}")
        print(f"   Avg confidence: {df['confidence'].mean():.1f}%")
        print("\n   Market breakdown:")
        for market, count in df['market'].value_counts().head(10).items():
            print(f"     {market}: {count}")

def main():
    parser = argparse.ArgumentParser(description='NFL Props Data Scraper')
    parser.add_argument(
        '--source',
        choices=['odds-api', 'prizepicks', 'manual'],
        default='manual',
        help='Data source to use'
    )
    parser.add_argument(
        '--api-key',
        help='The Odds API key (or set ODDS_API_KEY env var)'
    )
    
    args = parser.parse_args()
    
    print("\n" + "🏈"*35)
    print("NFL PROPS DATA SCRAPER")
    print("🏈"*35 + "\n")
    
    scraper = NFLPropsScraper(api_key=args.api_key)
    
    if args.source == 'odds-api':
        props = scraper.fetch_from_odds_api()
        if props:
            scraper.save_props(props)
    
    elif args.source == 'prizepicks':
        props = scraper.fetch_from_prizepicks()
        if props:
            scraper.save_props(props)
    
    elif args.source == 'manual':
        scraper.manual_entry_helper()
    
    print("\n" + "="*70)
    print("✅ DONE!")
    print("="*70)
    
    if args.source != 'manual':
        print("\n📝 Next steps:")
        print("1. Review the generated CSV: data/nfl_props.csv")
        print("2. Run system: python3 GitHub/optimized_6_parlay_system.py")
        print("3. Check output: deployment_results/")

if __name__ == '__main__':
    main()
