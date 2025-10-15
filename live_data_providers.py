#!/usr/bin/env python3
"""
LIVE DATA PROVIDERS
Fetch real props from Venice, PrizePicks, and other sources
"""

import os
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
import json

class PropsProvider:
    """Base class for prop providers"""
    
    def fetch_props(self, league: str) -> List[Dict]:
        """Fetch props for a given league"""
        raise NotImplementedError


class VeniceProvider(PropsProvider):
    """Venice API provider for props"""
    
    def __init__(self):
        self.api_key = os.getenv("VENICE_API_KEY")
        self.base_url = "https://api.venice.ai"  # TODO: Verify URL
    
    def fetch_props(self, league: str) -> List[Dict]:
        """
        Fetch props from Venice API
        
        TODO: Implement real API call when credentials available
        Returns list of dicts with: player, market, line, confidence, team, prediction
        """
        if not self.api_key:
            print("⚠️  Venice API key not set. Skipping Venice provider.")
            return []
        
        # TODO: Implement real API call
        # import requests
        # headers = {"Authorization": f"Bearer {self.api_key}"}
        # response = requests.get(f"{self.base_url}/props/{league}", headers=headers)
        # return response.json()
        
        return []


class PrizePicksProvider(PropsProvider):
    """PrizePicks scraper/API provider"""
    
    def __init__(self):
        self.enabled = True
    
    def fetch_props(self, league: str) -> List[Dict]:
        """
        Fetch props from PrizePicks public API
        
        Returns list of dicts with: player, market, line, confidence, team, prediction
        """
        try:
            import requests
            
            # PrizePicks public API endpoint
            url = "https://api.prizepicks.com/projections"
            
            # Map our league names to PrizePicks IDs
            league_map = {
                'NFL': 9,
                'NBA': 7,
                'MLB': 2,
                'NHL': 8,
                'SOCCER': 82,
                'CFB': 15
            }
            
            league_id = league_map.get(league.upper())
            if not league_id:
                print(f"⚠️  PrizePicks: Unknown league '{league}'")
                return []
            
            params = {"league_id": league_id}
            headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
            
            # Try with retry on rate limit
            import time
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    response = requests.get(url, params=params, headers=headers, timeout=10)
                    response.raise_for_status()
                    break
                except requests.exceptions.HTTPError as e:
                    if e.response.status_code == 429 and attempt < max_retries - 1:
                        wait_time = 2 ** attempt  # Exponential backoff
                        print(f"⚠️  Rate limited. Retrying in {wait_time}s...")
                        time.sleep(wait_time)
                    else:
                        raise
            
            data = response.json()
            
            if 'data' not in data:
                return []
            
            props = []
            projections = data.get('data', [])
            included = data.get('included', [])
            
            # Build player lookup
            players = {}
            for item in included:
                if item.get('type') == 'new_player':
                    player_id = item.get('id')
                    players[player_id] = {
                        'name': item.get('attributes', {}).get('name'),
                        'team': item.get('attributes', {}).get('team')
                    }
            
            # Map PrizePicks stat types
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
                'fantasy_points': 'fantasy_points',
                'strikeouts': 'strikeouts',
                'hits': 'hits',
                'home_runs': 'home_runs',
                'total_bases': 'total_bases',
                'rbi': 'rbi',
                'pitcher_outs': 'pitching_outs'
            }
            
            # Base confidence by prop type
            confidence_base = {
                'pass_yards': 72, 'rush_yards': 70, 'rec_yards': 71,
                'receptions': 74, 'pass_tds': 68, 'rush_tds': 65,
                'rec_tds': 65, 'strikeouts': 75, 'hits': 73,
                'home_runs': 68, 'total_bases': 71, 'pitching_outs': 76
            }
            
            for proj in projections:
                attrs = proj.get('attributes', {})
                relationships = proj.get('relationships', {})
                
                player_rel = relationships.get('new_player', {}).get('data', {})
                player_id = player_rel.get('id')
                
                if not player_id or player_id not in players:
                    continue
                
                player_info = players[player_id]
                stat_type = attrs.get('stat_type', '').lower()
                market = stat_map.get(stat_type, stat_type)
                line_score = attrs.get('line_score')
                
                if not market or line_score is None:
                    continue
                
                props.append({
                    'player': player_info['name'],
                    'market': market,
                    'line': float(line_score),
                    'confidence': confidence_base.get(market, 70),
                    'team': player_info['team'] or 'N/A',
                    'prediction': 'OVER',
                    'game_id': f"{league}-{datetime.now().strftime('%Y%m%d')}",
                    'stadium': ''
                })
            
            return props
            
        except ImportError:
            print("❌ PrizePicks: 'requests' library not installed. Run: pip install requests")
            return []
        except Exception as e:
            print(f"❌ PrizePicks error: {e}")
            return []


class UnderdogProvider(PropsProvider):
    """Underdog Fantasy provider"""
    
    def fetch_props(self, league: str) -> List[Dict]:
        """
        Fetch props from Underdog
        
        TODO: Implement Underdog API/scraping
        """
        return []


class CSVProvider(PropsProvider):
    """Fallback CSV provider for local data"""
    
    def __init__(self, csv_file: str = "data/daily_props.csv"):
        self.csv_file = csv_file
    
    def fetch_props(self, league: str = None) -> List[Dict]:
        """Load props from CSV file"""
        try:
            # Prefer league-specific file if provided and exists
            csv_path = self.csv_file
            if league:
                league_lower = league.strip().lower()
                league_specific = f"data/{league_lower}_props.csv"
                if os.path.exists(league_specific):
                    csv_path = league_specific
            
            df = pd.read_csv(csv_path)
            
            # Convert DataFrame to list of dicts
            props = df.to_dict('records')
            
            # Filter by league if specified
            if league:
                props = [p for p in props if p.get('team', '').upper() in self._get_league_teams(league)]
            
            print(f"✅ Loaded {len(props)} props from CSV ({os.path.basename(csv_path)})")
            return props
        
        except Exception as e:
            print(f"❌ Error loading CSV: {e}")
            return []
    
    def _get_league_teams(self, league: str) -> List[str]:
        """Map league to team abbreviations"""
        league_map = {
            'MLB': ['CHC', 'NYY', 'LAD', 'BOS', 'SF', 'ATL', 'MIL', 'SD', 'TB', 'HOU', 
                   'TOR', 'MIN', 'CLE', 'CWS', 'DET', 'KC', 'SEA', 'TEX', 'OAK', 'LAA',
                   'ARI', 'COL', 'MIA', 'NYM', 'PHI', 'PIT', 'STL', 'WSH', 'BAL', 'CIN'],
            'NFL': ['KC', 'BUF', 'SF', 'PHI', 'DAL', 'BAL', 'DET', 'LAR', 'MIA', 'CLE'],
            'NBA': ['LAL', 'BOS', 'GSW', 'PHX', 'MIL', 'DEN', 'MIA', 'PHI', 'DAL', 'LAC']
        }
        return league_map.get(league.upper(), [])


class LivePropsAggregator:
    """Aggregate props from multiple providers"""
    
    def __init__(self):
        self.providers = [
            VeniceProvider(),
            PrizePicksProvider(),
            UnderdogProvider(),
            CSVProvider()  # Fallback
        ]
    
    def fetch_all_props(self, league: str) -> pd.DataFrame:
        """
        Fetch props from all providers and aggregate
        
        Returns: DataFrame with columns: player, market, line, confidence, team, prediction
        """
        all_props = []
        
        for provider in self.providers:
            try:
                props = provider.fetch_props(league)
                if props:
                    print(f"   ✅ {provider.__class__.__name__}: {len(props)} props")
                    all_props.extend(props)
            except Exception as e:
                print(f"   ⚠️  {provider.__class__.__name__} failed: {e}")
        
        if not all_props:
            print("❌ No props found from any provider!")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(all_props)
        
        # Ensure required columns exist
        required_cols = ['player', 'market', 'line', 'confidence', 'team']
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            print(f"⚠️  Missing columns: {missing}")
        
        # Add prediction column if missing
        if 'prediction' not in df.columns:
            df['prediction'] = 'OVER'  # Default to OVER
        
        print(f"📊 Total: {len(df)} props aggregated")
        return df
    
    def save_to_csv(self, df: pd.DataFrame, output_file: str = "deployment_results/live_props.csv"):
        """Save aggregated props to CSV"""
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        df.to_csv(output_file, index=False)
        print(f"💾 Saved to {output_file}")


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

if __name__ == "__main__":
    # Example 1: Fetch live MLB props
    aggregator = LivePropsAggregator()
    mlb_props = aggregator.fetch_all_props("MLB")
    
    if not mlb_props.empty:
        print("\n📋 Sample Props:")
        print(mlb_props.head())
        
        # Save to CSV
        aggregator.save_to_csv(mlb_props)
    
    # Example 2: Use with optimized_6_parlay_system
    # from optimized_6_parlay_system import OptimizedSixParlaySystem
    # system = OptimizedSixParlaySystem()
    # parlays = system.build_six_parlays(mlb_props)
