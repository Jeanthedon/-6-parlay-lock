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
            api_key: SportsDataIO API key (if available)
        """
        self.api_key = api_key or os.getenv("SPORTSDATAIO_API_KEY")
        self.games_data = []
        self.props_data = []
        
    def fetch_week_games(self, week: int) -> List[Dict]:
        """
        Fetch all games for a specific week.
        
        Args:
            week: NFL week number (1-7)
            
        Returns:
            List of game dictionaries with stats
        """
        print(f"📅 Fetching Week {week} games ({NFL_2025_WEEKS[week]['start']} to {NFL_2025_WEEKS[week]['end']})...")
        
        if self.api_key:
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
    
    def _fetch_from_espn(self, week: int) -> List[Dict]:
        """
        Fetch from ESPN API (free, good coverage).
        
        ESPN API Endpoints:
        - http://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=20250904-20250908
        - http://sports.core.api.espn.com/v2/sports/football/leagues/nfl/seasons/2025/types/2/weeks/{week}/events
        """
        print("   Using ESPN API (free tier)...")
        
        # TODO: Implement actual API call
        print("   ⚠️  ESPN API implementation pending")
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
