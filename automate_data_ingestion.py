#!/usr/bin/env python3
"""
Automate Data Ingestion
Fetch NFL prop data from available providers and write to data/nfl_props.csv.

Supported providers (in order of preference):
1. SportsDataIO (requires SPORTSDATAIO_API_KEY, season, and week)
2. The Odds API (fallback, requires ODDS_API_KEY)
"""

import os
from datetime import datetime, timezone
from typing import Any, Dict, List

import pandas as pd
import requests
from dotenv import load_dotenv

# Configuration
# Environment / API configuration
# Odds API configuration
SPORT_KEY = 'americanfootball_nfl'
REGIONS = 'us'
MARKETS = 'h2h,spreads,totals'  # Adjust markets as needed
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
OUTPUT_FILE = os.path.join(DATA_DIR, 'nfl_props.csv')

load_dotenv()


def american_odds_to_confidence(odds: int) -> float:
    """
    Convert American odds to implied probability (confidence percentage).

    American odds format:
    - Negative (e.g., -110): Favorite. Formula: |odds| / (|odds| + 100)
    - Positive (e.g., +150): Underdog. Formula: 100 / (odds + 100)

    Returns confidence as percentage (0-100).
    """
    if odds < 0:
        # Favorite: -110 means you bet $110 to win $100
        return abs(odds) / (abs(odds) + 100) * 100
    elif odds > 0:
        # Underdog: +150 means you bet $100 to win $150
        return 100 / (odds + 100) * 100
    else:
        # Even odds (rare)
        return 50.0


def ensure_data_dir() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)


def fetch_sportsdataio_props(save_path: str) -> int:
    """Fetch props via SportsDataIO PlayerProps endpoint."""

    api_key = os.getenv('SPORTSDATAIO_API_KEY')
    season = os.getenv('SPORTSDATAIO_SEASON')
    week = os.getenv('SPORTSDATAIO_WEEK')

    if not api_key:
        print('⚠️  SportsDataIO API key not set. Skipping provider.')
        return 0

    if not (season and week):
        print('⚠️  SPORTSDataIO season/week not provided. Set SPORTSDATAIO_SEASON and SPORTSDATAIO_WEEK.')
        return 0

    base_url = os.getenv('SPORTSDATAIO_BASE_URL', 'https://api.sportsdata.io/v3/nfl/odds/json')
    url = f"{base_url}/PlayerPropsByWeek/{season}/{week}"

    try:
        resp = requests.get(
            url,
            headers={'Ocp-Apim-Subscription-Key': api_key},
            timeout=25,
        )
    except requests.RequestException as exc:
        print(f"❌ Failed to reach SportsDataIO: {exc}")
        return 0

    if resp.status_code != 200:
        message = ''
        try:
            message = resp.json().get('Message', '') or resp.json().get('message', '')
        except ValueError:
            message = resp.text
        print(f"❌ SportsDataIO error (status {resp.status_code}): {message}")
        return 0

    try:
        data = resp.json()
    except ValueError:
        print('❌ SportsDataIO returned invalid JSON.')
        return 0

    records: List[Dict[str, Any]] = []
    for prop in data:
        name = prop.get('Name', '').strip()
        description = prop.get('Description', '')  # The market type (e.g., "Fantasy Points", "Passing Yards")
        over_under = prop.get('OverUnder', '')  # The line
        over_payout = prop.get('OverPayout', 0)
        under_payout = prop.get('UnderPayout', 0)

        # Calculate implied probability for both sides
        over_confidence = american_odds_to_confidence(over_payout) if over_payout else 50.0
        under_confidence = american_odds_to_confidence(under_payout) if under_payout else 50.0

        # Determine prediction based on which side has better odds (higher confidence)
        if over_confidence > under_confidence:
            prediction = 'over'
            confidence = over_confidence
        else:
            prediction = 'under'
            confidence = under_confidence

        record: Dict[str, Any] = {
            'player': name,
            'market': description,
            'line': over_under,
            'confidence': confidence,
            'team': prop.get('Team', ''),
            'game_id': prop.get('ScoreID'),
            'prediction': prediction,
            'commence_time': prop.get('DateTime'),
            'opponent': prop.get('Opponent', ''),
            'over_payout': over_payout,
            'under_payout': under_payout,
            'fetched_at': datetime.now(timezone.utc).isoformat(),
            'provider': 'SportsDataIO',
        }
        records.append(record)

    if not records:
        print('⚠️  SportsDataIO returned zero props.')
        return 0

    df = pd.DataFrame(records)
    df.to_csv(save_path, index=False)
    print(f"✅ SportsDataIO: saved {len(df)} props to {save_path}")
    return len(df)


def fetch_odds_api_props(save_path: str) -> int:
    """Fetch props via The Odds API."""

    api_key = os.getenv('ODDS_API_KEY')
    if not api_key:
        print('⚠️  ODDS_API_KEY not set. Skipping Odds API provider.')
        return 0

    url = f"https://api.the-odds-api.com/v4/sports/{SPORT_KEY}/odds"
    params = {
        'apiKey': api_key,
        'regions': REGIONS,
        'markets': MARKETS,
    }

    try:
        resp = requests.get(url, params=params, timeout=20)
    except requests.RequestException as exc:
        print(f"❌ Failed to reach Odds API: {exc}")
        return 0

    if resp.status_code != 200:
        message = ''
        try:
            message = resp.json().get('message', '')
        except ValueError:
            message = resp.text
        print(f"❌ Odds API error (status {resp.status_code}): {message}")
        return 0

    try:
        data = resp.json()
    except ValueError:
        print('❌ Odds API returned invalid JSON.')
        return 0

    records: List[Dict[str, Any]] = []
    for event in data:
        game_id = event.get('id')
        commence = event.get('commence_time')
        for bookmaker in event.get('bookmakers', []):
            book_title = bookmaker.get('title', '')
            for market in bookmaker.get('markets', []):
                m_key = market.get('key')
                for outcome in market.get('outcomes', []):
                    record: Dict[str, Any] = {
                        'player': outcome.get('name', '').strip(),
                        'market': m_key,
                        'line': outcome.get('point', ''),
                        'confidence': 0.0,
                        'team': book_title,
                        'game_id': game_id,
                        'prediction': outcome.get('name', ''),
                        'commence_time': commence,
                        'fetched_at': datetime.now(timezone.utc).isoformat(),
                        'provider': 'TheOddsAPI',
                    }
                    records.append(record)

    if not records:
        print('⚠️  Odds API returned zero props.')
        return 0

    df = pd.DataFrame(records)
    df.to_csv(save_path, index=False)
    print(f"✅ Odds API: saved {len(df)} props to {save_path}")
    return len(df)


def fetch_nfl_props(save_path: str = OUTPUT_FILE) -> int:
    """Attempt all providers until data is saved. Returns number of props saved."""

    ensure_data_dir()

    # Primary: SportsDataIO
    count = fetch_sportsdataio_props(save_path)
    if count:
        return count

    # Fallback: Odds API
    count = fetch_odds_api_props(save_path)
    if count:
        return count

    print('⚠️  No providers succeeded. Existing data (if any) left untouched.')
    return 0


def main() -> None:
    fetch_nfl_props()


if __name__ == '__main__':
    main()
