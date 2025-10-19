#!/usr/bin/env python3
"""
NFL 2025 Real Historical Data Fetcher (Option B)
================================================

Fetches actual NFL game data from 2025 Season Weeks 1-7 for calibration.

Data Sources (Priority Order):
1. SportsDataIO API (paid, most comprehensive)
2. ESPN API (free, good coverage)
3. NFL.com scraping (fallback)

Required Fields:
- player: Player name
- game_date: When game occurred
- stat_type: passing_yards, receiving_yards, receptions, rushing_yards
- season_avg_before: Season average BEFORE this game
- line: The prop line we're testing against
- actual: Actual stat achieved in game
- opponent: Who they played against
- home_away: "home" or "away"
- weather: "dome", "clear", "rain", "snow"

Output: CSV file compatible with historical_calibrator.py
Target: 100+ real games with full context
"""

import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional
import requests
import time

# 2025 NFL Season - Week 1-7 dates
NFL_2025_WEEKS = {
    1: {"start": "2025-09-04", "end": "2025-09-08"},
    2: {"start": "2025-09-11", "end": "2025-09-15"},
    3: {"start": "2025-09-18", "end": "2025-09-22"},
    4: {"start": "2025-09-25", "end": "2025-09-29"},
    5: {"start": "2025-10-02", "end": "2025-10-06"},
    6: {"start": "2025-10-09", "end": "2025-10-13"},
    7: {"start": "2025-10-16", "end": "2025-10-20"}  # Current week
}

# Stadium weather data (dome vs outdoor)
DOME_STADIUMS = {
    "ATL": "dome",  # Mercedes-Benz Stadium
    "NO": "dome",   # Caesars Superdome
    "DET": "dome",  # Ford Field
    "MIN": "dome",  # U.S. Bank Stadium
    "LV": "dome",   # Allegiant Stadium
    "LAR": "dome",  # SoFi Stadium
    "LAC": "dome",  # SoFi Stadium
    "ARI": "dome",  # State Farm Stadium (retractable, usually closed)
    "IND": "dome",  # Lucas Oil Stadium (retractable)
    "DAL": "dome",  # AT&T Stadium (retractable)
}


class NFLDataFetcher2025:
    """Fetches real 2025 NFL game data for calibration."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize fetcher.
        
        Args:
            api_key: The Odds API key (ODDS_API_KEY env var)
        """
        # Check for ODDS_API_KEY first (what user has)
        self.odds_api_key = os.getenv("ODDS_API_KEY")
        self.sportsdataio_key = api_key or os.getenv("SPORTSDATAIO_API_KEY")
        self.games_data = []
        self.props_data = []
        self.base_url = "https://api.the-odds-api.com/v4"
        
    def fetch_week_games(self, week: int) -> List[Dict]:
        """
        Fetch all games for a specific week.
        
        Args:
            week: NFL week number (1-7)
            
        Returns:
            List of game dictionaries with stats
        """
        print(f"📅 Fetching Week {week} games ({NFL_2025_WEEKS[week]['start']} to {NFL_2025_WEEKS[week]['end']})...")
        
        if self.odds_api_key:
            return self._fetch_from_odds_api(week)
        elif self.sportsdataio_key:
            return self._fetch_from_sportsdataio(week)
        else:
            return self._fetch_from_espn(week)
    
    def _fetch_from_sportsdataio(self, week: int) -> List[Dict]:
        """
        Fetch from SportsDataIO API (paid, comprehensive).
        
        API Endpoints:
        - https://api.sportsdata.io/v3/nfl/stats/json/PlayerGameStatsByWeek/2025/{week}
        - https://api.sportsdata.io/v3/nfl/stats/json/PlayerSeasonStats/2025
        """
        print("   Using SportsDataIO API...")
        
        # TODO: Implement actual API call
        # For now, return empty to fall back to ESPN
        print("   ⚠️  SportsDataIO implementation pending - falling back to ESPN")
        return []
    
    def _fetch_from_odds_api(self, week: int) -> List[Dict]:
        """
        Fetch from The Odds API (user's current API key).
        Note: The Odds API provides lines/odds but not game results.
        This will fetch completed games and use ESPN for actual stats.
        
        Args:
            week: NFL week number
            
        Returns:
            List of game data dictionaries
        """
        print(f"   Using The Odds API (API Key: ...{self.odds_api_key[-8:]})")
        
        games_data = []
        
        try:
            # Fetch completed NFL games for this week
            url = f"{self.base_url}/sports/americanfootball_nfl/scores"
            params = {
                'apiKey': self.odds_api_key,
                'daysFrom': 3  # Look back 3 days for completed games
            }
            
            print(f"   📡 Fetching from: {url}")
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            print(f"   ✅ Found {len(data)} completed games")
            
            # NOTE: The Odds API doesn't provide player stats
            # Need to use ESPN API for actual player performance
            print("   ℹ️  The Odds API provides lines but not player stats")
            print("   ℹ️  Falling back to ESPN API for player stats...")
            
            # Fall back to ESPN for actual stats
            return self._fetch_from_espn(week)
            
        except requests.exceptions.RequestException as e:
            print(f"   ❌ API Error: {e}")
            print("   ⚠️  Falling back to ESPN API...")
            return self._fetch_from_espn(week)
    
    def _fetch_from_espn(self, week: int) -> List[Dict]:
        """
        Fetch from ESPN API (free, good coverage).
        
        ESPN API Endpoints:
        - http://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard
        - http://sports.core.api.espn.com/v2/sports/football/leagues/nfl/seasons/2025/types/2/weeks/{week}/events
        """
        print("   Using ESPN API (free tier)...")
        
        games_data = []
        week_dates = NFL_2025_WEEKS.get(week)
        
        if not week_dates:
            print(f"   ❌ Invalid week: {week}")
            return []
        
        try:
            # ESPN Scoreboard API - gets completed games
            url = "http://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
            params = {
                'limit': 100,
                'dates': f"{week_dates['start'].replace('-', '')}-{week_dates['end'].replace('-', '')}"
            }
            
            print(f"   📡 Fetching Week {week}: {week_dates['start']} to {week_dates['end']}")
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            events = data.get('events', [])
            print(f"   ✅ Found {len(events)} games")
            
            # Parse each game for player stats
            for event in events:
                game_id = event.get('id')
                game_date = event.get('date', '')[:10]  # YYYY-MM-DD
                
                # Get detailed box score for player stats
                box_score_url = f"http://sports.core.api.espn.com/v2/sports/football/leagues/nfl/events/{game_id}/competitions/{game_id}/competitors"
                
                try:
                    box_response = requests.get(box_score_url, timeout=10)
                    box_response.raise_for_status()
                    competitors = box_response.json()
                    
                    # Parse home/away teams
                    for competitor in competitors.get('items', []):
                        team_data = requests.get(competitor.get('$ref'), timeout=10).json()
                        is_home = team_data.get('homeAway') == 'home'
                        team_abbr = team_data.get('team', {}).get('abbreviation')
                        
                        # Get roster and stats
                        roster_url = team_data.get('roster', {}).get('$ref')
                        if roster_url:
                            roster_response = requests.get(roster_url, timeout=10)
                            roster_data = roster_response.json()
                            
                            # Parse player stats
                            for athlete_data in roster_data.get('entries', []):
                                athlete = athlete_data.get('athlete', {})
                                player_name = athlete.get('displayName')
                                
                                # Get stats reference
                                stats_url = athlete_data.get('statistics', {}).get('$ref')
                                if stats_url:
                                    stats_response = requests.get(stats_url, timeout=10)
                                    stats = stats_response.json()
                                    
                                    # Extract relevant stats
                                    game_stats = self._parse_espn_stats(
                                        player_name, stats, team_abbr, 
                                        is_home, game_date, week
                                    )
                                    games_data.extend(game_stats)
                    
                    # Rate limit: Small delay between games
                    time.sleep(0.5)
                    
                except requests.exceptions.RequestException as box_err:
                    print(f"   ⚠️  Failed to fetch box score for game {game_id}: {box_err}")
                    continue
            
            print(f"   ✅ Parsed {len(games_data)} player stats")
            return games_data
            
        except requests.exceptions.RequestException as e:
            print(f"   ❌ ESPN API Error: {e}")
            print("   ⚠️  ESPN API implementation needs refinement")
            return []
    
    def _scrape_nfl_com(self, week: int) -> List[Dict]:
        """
        Scrape NFL.com box scores (fallback method).
        
        URL Pattern:
        - https://www.nfl.com/games/[team]-at-[team]-2025-reg-{week}
        """
        print("   Scraping NFL.com (fallback)...")
        
        # TODO: Implement scraping logic
        print("   ⚠️  NFL.com scraping implementation pending")
        return []
    
    def _parse_espn_stats(self, player: str, stats: Dict, team: str, 
                          is_home: bool, game_date: str, week: int) -> List[Dict]:
        """
        Parse ESPN stats JSON into our format.
        
        Args:
            player: Player name
            stats: Stats dictionary from ESPN API
            team: Team abbreviation
            is_home: Whether home or away
            game_date: Game date (YYYY-MM-DD)
            week: Week number
            
        Returns:
            List of stat dictionaries
        """
        parsed_stats = []
        
        # ESPN stat categories mapping
        stat_map = {
            'passing_yards': ['passingYards', 'passYds'],
            'rushing_yards': ['rushingYards', 'rushYds'],
            'receiving_yards': ['receivingYards', 'recYds'],
            'receptions': ['receptions', 'rec']
        }
        
        for stat_type, espn_keys in stat_map.items():
            for key in espn_keys:
                value = stats.get(key)
                if value is not None:
                    parsed_stats.append({
                        'player': player,
                        'stat_type': stat_type,
                        'actual': float(value),
                        'team': team,
                        'home_away': 'home' if is_home else 'away',
                        'game_date': game_date,
                        'week': week,
                        'opponent': None,  # Will be filled later
                        'season_avg_before': 0.0,  # Will be calculated later
                        'weather': self.determine_weather(team, game_date)
                    })
                    break  # Found the stat, don't check other keys
        
        return parsed_stats
    
    def calculate_season_avg_before_game(self, player: str, stat_type: str, 
                                          week: int, games_data: List[Dict]) -> float:
        """
        Calculate player's season average BEFORE this specific game.
        
        Args:
            player: Player name
            stat_type: Stat category
            week: Week number of the game
            games_data: All game data
            
        Returns:
            Season average before this game
        """
        # Filter to games BEFORE this week for this player
        prior_games = [
            g for g in games_data
            if g.get('player') == player 
            and g.get('stat_type') == stat_type
            and g.get('week', 999) < week
        ]
        
        if not prior_games:
            return 0.0
        
        total = sum(g.get('actual', 0) for g in prior_games)
        return round(total / len(prior_games), 1)
    
    def determine_weather(self, team: str, game_date: str, 
                          week_weather_data: Optional[Dict] = None) -> str:
        """
        Determine weather conditions for game.
        
        Args:
            team: Home team abbreviation
            game_date: Date of game
            week_weather_data: Optional weather API data
            
        Returns:
            "dome", "clear", "rain", or "snow"
        """
        # Check if dome stadium
        if team in DOME_STADIUMS:
            return "dome"
        
        # TODO: Integrate weather API for outdoor games
        # For now, default to "clear" for outdoor stadiums
        return "clear"
    
    def generate_prop_questions(self, games_data: List[Dict]) -> List[Dict]:
        """
        Convert raw game data into prop question format.
        
        Args:
            games_data: List of game stat dictionaries
            
        Returns:
            List of prop questions for historical_calibrator.py
        """
        props = []
        
        for game in games_data:
            # Extract required fields
            player = game.get('player')
            stat_type = game.get('stat_type')
            actual = game.get('actual', 0)
            season_avg = game.get('season_avg_before', 0)
            opponent = game.get('opponent')
            home_away = game.get('home_away', 'home')
            weather = game.get('weather', 'clear')
            game_date = game.get('game_date')
            week = game.get('week')
            
            if not all([player, stat_type, actual is not None]):
                continue
            
            # Generate prop line (use season average as baseline)
            # Add slight variance to create realistic lines
            line = season_avg
            
            # Create prop question
            prop = {
                'player': player,
                'stat_type': stat_type,
                'line': line,
                'season_avg': season_avg,
                'actual': actual,
                'opponent': opponent,
                'home_away': home_away,
                'weather': weather,
                'game_date': game_date,
                'week': week,
                'question': f"{player} {stat_type.replace('_', ' ').title()} O/U {line} vs {opponent}",
                'correct_answer': 'over' if actual > line else 'under'
            }
            
            props.append(prop)
        
        return props
    
    def save_to_csv(self, props: List[Dict], filename: str = None):
        """
        Save props to CSV file for historical_calibrator.py.
        
        Args:
            props: List of prop dictionaries
            filename: Output filename (auto-generated if None)
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data/nfl_2025_historical_weeks1-7_{timestamp}.csv"
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        # Write CSV
        import csv
        
        if not props:
            print("⚠️  No props to save")
            return
        
        fieldnames = [
            'player', 'stat_type', 'line', 'season_avg', 'actual',
            'opponent', 'home_away', 'weather', 'game_date', 'week',
            'question', 'correct_answer'
        ]
        
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(props)
        
        print(f"✅ Saved {len(props)} props to {filename}")
        return filename
    
    def fetch_all_weeks(self, weeks: List[int] = None) -> List[Dict]:
        """
        Fetch data for multiple weeks.
        
        Args:
            weeks: List of week numbers (defaults to 1-7)
            
        Returns:
            Combined list of all game data
        """
        if weeks is None:
            weeks = list(range(1, 8))  # Weeks 1-7
        
        all_games = []
        
        for week in weeks:
            week_games = self.fetch_week_games(week)
            all_games.extend(week_games)
        
        return all_games
    
    def run_full_fetch(self):
        """
        Main execution: Fetch all weeks and save to CSV.
        """
        print("=" * 80)
        print("🏈 NFL 2025 Historical Data Fetcher (Weeks 1-7)")
        print("=" * 80)
        print()
        
        # Fetch all weeks
        print("📊 Fetching 2025 NFL Season data...")
        all_games = self.fetch_all_weeks()
        
        if not all_games:
            print()
            print("❌ No data fetched!")
            print()
            print("💡 Next Steps:")
            print("   1. Implement SportsDataIO API integration (set SPORTSDATAIO_API_KEY)")
            print("   2. OR implement ESPN API scraping")
            print("   3. OR implement NFL.com box score scraping")
            print()
            print("🔑 To use SportsDataIO:")
            print("   export SPORTSDATAIO_API_KEY='your_key_here'")
            print("   python3 nfl_data_fetcher_2025.py")
            print()
            return None
        
        # Generate prop questions
        print(f"✅ Fetched {len(all_games)} game stats")
        print("🎯 Generating prop questions...")
        props = self.generate_prop_questions(all_games)
        
        # Save to CSV
        print(f"✅ Generated {len(props)} prop questions")
        filename = self.save_to_csv(props)
        
        print()
        print("=" * 80)
        print("✅ Data Fetch Complete!")
        print("=" * 80)
        print()
        print(f"📁 Output file: {filename}")
        print(f"📊 Total props: {len(props)}")
        print()
        print("💡 Next step:")
        print(f"   python3 historical_calibrator.py --data {filename}")
        print()
        
        return filename


def main():
    """Main execution."""
    print()
    fetcher = NFLDataFetcher2025()
    fetcher.run_full_fetch()
    print()


if __name__ == "__main__":
    main()
