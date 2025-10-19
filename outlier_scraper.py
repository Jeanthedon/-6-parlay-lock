#!/usr/bin/env python3
"""
Outlier.bet NFL Props Scraper
Fetches player props from Outlier's API for Week 7 (Oct 19-20, 2025)
"""

import requests
import pandas as pd
import json
from datetime import datetime
from typing import List, Dict, Optional

class OutlierScraper:
    """Scrape NFL props from Outlier.bet"""
    
    BASE_URL = "https://api.outlier.bet"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json',
            'Referer': 'https://outlier.bet/'
        })
    
    def fetch_nfl_props(self, week: Optional[int] = None) -> pd.DataFrame:
        """
        Fetch NFL player props from Outlier
        
        Args:
            week: NFL week number (default: current week)
        
        Returns:
            DataFrame with columns: player, market, line, confidence, team, game_id, prediction
        """
        print("🏈 Fetching NFL props from Outlier.bet...")
        
        # Try multiple endpoints (Outlier's API structure)
        endpoints = [
            f"{self.BASE_URL}/v3/projections/nfl",
            f"{self.BASE_URL}/v2/projections/nfl",
            f"{self.BASE_URL}/projections/nfl",
            "https://outlier.bet/api/projections/nfl"
        ]
        
        props_data = None
        for endpoint in endpoints:
            try:
                print(f"  Trying: {endpoint}")
                response = self.session.get(endpoint, timeout=10)
                
                if response.status_code == 200:
                    props_data = response.json()
                    print(f"  ✅ Success! Got data from {endpoint}")
                    break
                else:
                    print(f"  ❌ {response.status_code} error")
            except Exception as e:
                print(f"  ❌ Failed: {str(e)[:50]}")
                continue
        
        if not props_data:
            print("\n⚠️  All API endpoints failed. Using manual fallback...")
            return self._create_fallback_data()
        
        # Parse Outlier's response format
        props = self._parse_outlier_data(props_data)
        
        if len(props) == 0:
            print("⚠️  No props parsed. Using fallback data...")
            return self._create_fallback_data()
        
        print(f"✅ Fetched {len(props)} props from Outlier")
        return props
    
    def _parse_outlier_data(self, data: Dict) -> pd.DataFrame:
        """
        Parse Outlier's JSON response into our format
        
        Outlier typically returns:
        {
            "projections": [
                {
                    "player": "Patrick Mahomes",
                    "team": "KC",
                    "market": "passing_yards",
                    "line": 285.5,
                    "projection": 298.3,
                    "edge": 4.5,
                    "game_id": "...",
                    ...
                }
            ]
        }
        """
        props = []
        
        # Handle different response structures
        if isinstance(data, list):
            projections = data
        elif 'projections' in data:
            projections = data['projections']
        elif 'data' in data:
            projections = data['data']
        else:
            print(f"  ⚠️  Unknown data structure: {list(data.keys())[:5]}")
            return pd.DataFrame()
        
        for proj in projections:
            try:
                # Extract player info
                player = proj.get('player_name', proj.get('player', ''))
                team = proj.get('team', proj.get('team_abbr', ''))
                
                # Extract market (normalize naming)
                market = proj.get('market', proj.get('stat_type', ''))
                market = self._normalize_market_name(market)
                
                # Extract line and projection
                line = float(proj.get('line', proj.get('target', 0)))
                projection = float(proj.get('projection', proj.get('value', line)))
                
                # Calculate confidence based on edge
                edge = proj.get('edge', 0)
                if isinstance(edge, (int, float)):
                    # Outlier gives edge as percentage or raw value
                    confidence = self._calculate_confidence(projection, line, edge)
                else:
                    confidence = 70  # Default
                
                # Determine prediction (over/under)
                prediction = 'OVER' if projection > line else 'UNDER'
                
                # Extract game info
                game_id = proj.get('game_id', f"NFL-20251020")  # Default to Sunday
                if 'game_date' in proj:
                    game_date = proj['game_date'].split('T')[0].replace('-', '')
                    game_id = f"NFL-{game_date}"
                
                props.append({
                    'player': player,
                    'market': market,
                    'line': line,
                    'confidence': confidence,
                    'team': team,
                    'game_id': game_id,
                    'prediction': prediction
                })
            
            except Exception as e:
                print(f"  ⚠️  Error parsing prop: {str(e)}")
                continue
        
        return pd.DataFrame(props)
    
    def _normalize_market_name(self, market: str) -> str:
        """Convert Outlier market names to our standard format"""
        market_map = {
            'passing_yards': 'pass yards',
            'passing_tds': 'pass tds',
            'rushing_yards': 'rush yards',
            'rushing_tds': 'rush tds',
            'receiving_yards': 'receiving yards',
            'receiving_tds': 'receiving tds',
            'receptions': 'receptions',
            'pass_attempts': 'pass attempts',
            'completions': 'completions',
            'pass_rush_yards': 'pass+rush yds',
            'rec_rush_yards': 'rush+rec yds',
            'targets': 'targets',
            'longest_reception': 'longest reception',
            'fantasy_points': 'fantasy score',
            'tackles_assists': 'tackles+ast',
            'sacks': 'sacks',
            'interceptions': 'interceptions'
        }
        
        market_lower = market.lower().replace(' ', '_')
        return market_map.get(market_lower, market)
    
    def _calculate_confidence(self, projection: float, line: float, edge: float) -> int:
        """
        Calculate confidence based on Outlier's edge metric
        
        Edge interpretation:
        - High edge (>5%) = High confidence (75-85%)
        - Medium edge (2-5%) = Medium confidence (70-75%)
        - Low edge (<2%) = Lower confidence (65-70%)
        """
        # If edge is already percentage (0-100)
        if edge > 10:
            edge_pct = edge
        else:
            # Calculate percentage difference
            edge_pct = abs((projection - line) / line * 100)
        
        if edge_pct >= 10:
            return min(85, 75 + int(edge_pct / 2))
        elif edge_pct >= 5:
            return min(80, 70 + int(edge_pct))
        elif edge_pct >= 2:
            return 70 + int(edge_pct * 2)
        else:
            return 68
    
    def _create_fallback_data(self) -> pd.DataFrame:
        """
        Create fallback data if API fails
        Uses the template we already created
        """
        print("📋 Loading local Week 7 template as fallback...")
        
        try:
            template_path = "data/nfl_props_WEEK7_template.csv"
            df = pd.read_csv(template_path)
            print(f"✅ Loaded {len(df)} props from local template")
            return df
        except Exception as e:
            print(f"❌ Could not load template: {e}")
            return pd.DataFrame()
    
    def save_props(self, df: pd.DataFrame, output_path: str = "data/nfl_props.csv"):
        """Save props to CSV"""
        if len(df) == 0:
            print("❌ No props to save!")
            return False
        
        # Ensure all required columns exist
        required_cols = ['player', 'market', 'line', 'confidence', 'team', 'game_id', 'prediction']
        for col in required_cols:
            if col not in df.columns:
                print(f"⚠️  Missing column: {col}")
                return False
        
        # Sort by confidence (highest first)
        df = df.sort_values('confidence', ascending=False)
        
        # Save
        df.to_csv(output_path, index=False)
        print(f"✅ Saved {len(df)} props to {output_path}")
        
        # Show sample
        print("\n📊 Sample props:")
        print(df.head(10).to_string(index=False))
        
        return True


def main():
    """Main execution"""
    print("🏈 OUTLIER NFL PROPS SCRAPER")
    print("=" * 60)
    
    scraper = OutlierScraper()
    
    # Fetch props
    props_df = scraper.fetch_nfl_props()
    
    if len(props_df) == 0:
        print("\n❌ No props fetched. Exiting.")
        return
    
    # Save to data/nfl_props.csv
    success = scraper.save_props(props_df, "data/nfl_props.csv")
    
    if success:
        print("\n✅ SUCCESS! Props ready for betting system.")
        print("\n🎯 Next step:")
        print("   python3 GitHub/optimized_6_parlay_system.py")
    else:
        print("\n❌ Failed to save props.")


if __name__ == "__main__":
    main()
