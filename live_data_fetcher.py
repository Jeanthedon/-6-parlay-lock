#!/usr/bin/env python3
"""NFL live prop data pipeline.

This module fetches NFL player props and game context from public APIs and caches
results locally for reuse by the betting pipeline. The primary source uses
The Odds API (https://the-odds-api.com/) and falls back to ESPN data for
schedule/context details.

Environment variables:
    ODDS_API_KEY: API key issued by The Odds API (optional but recommended).

The script writes a JSON cache to ``data/live_props_cache.json`` and prints
summary statistics when executed directly.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

CACHE_PATH = Path("data/live_props_cache.json")
CACHE_MAX_AGE_SECONDS = 3600  # 1 hour


@dataclass
class OddsAPISource:
    """Descriptor for a market fetch from The Odds API."""

    url: str = "https://api.the-odds-api.com/v4/sports/americanfootball_nfl/odds"
    markets: List[str] = field(
        default_factory=lambda: [
            "player_pass_tds",
            "player_rush_yds",
            "player_receptions",
        ]
    )
    regions: str = "us"
    odds_format: str = "american"

    @property
    def api_key(self) -> Optional[str]:
        return os.getenv("ODDS_API_KEY")


@dataclass
class NFLSources:
    odds_api: OddsAPISource = field(default_factory=OddsAPISource)
    espn_scoreboard_url: str = (
        "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
    )


class NFLPropsLiveFetcher:
    """Fetch live NFL props from The Odds API and ESPN."""

    def __init__(self, sources: Optional[NFLSources] = None) -> None:
        self.sources = sources or NFLSources()
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def fetch_all_props(self) -> Dict[str, Any]:
        """Fetch prop markets and game metadata, then cache the results."""
        payload: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "props": [],
            "games": [],
        }

        if self.sources.odds_api.api_key:
            payload["props"].extend(self._fetch_odds_api())
        else:
            print("⚠️  ODDS_API_KEY not set; skipping The Odds API fetch")

        payload["games"].extend(self._fetch_espn_games())
        self._save_cache(payload)
        return payload

    def load_cache(self) -> Optional[Dict[str, Any]]:
        """Load cached props when they are still considered fresh."""

        if not CACHE_PATH.exists():
            return None

        try:
            with CACHE_PATH.open("r", encoding="utf-8") as handle:
                cached = json.load(handle)
            cached_time = datetime.fromisoformat(cached["timestamp"])
        except (json.JSONDecodeError, KeyError, ValueError) as exc:
            print(f"⚠️  Invalid cache detected ({exc}); ignoring")
            return None

        age = (datetime.now(timezone.utc) - cached_time).total_seconds()
        if age < CACHE_MAX_AGE_SECONDS:
            print(
                f"📦 Using cached data from {cached_time.isoformat()} "
                f"({int(age // 60)} min old)"
            )
            return cached

        return None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _fetch_odds_api(self) -> List[Dict[str, Any]]:
        """Fetch configured markets from The Odds API."""
        source = self.sources.odds_api
        props: List[Dict[str, Any]] = []

        for market in source.markets:
            params: Dict[str, Any] = {
                "apiKey": source.api_key,
                "regions": source.regions,
                "markets": market,
                "oddsFormat": source.odds_format,
            }

            try:
                response = requests.get(source.url, params=params, timeout=10)
                response.raise_for_status()
            except requests.RequestException as exc:
                print(f"❌ Failed to fetch {market}: {exc}")
                continue

            props.extend(self._parse_odds_api(response.json(), market))
            time.sleep(1)  # Basic rate limiting per API guidance

        print(f"✅ Retrieved {len(props)} props from The Odds API")
        return props

    def _parse_odds_api(self, payload: List[Dict[str, Any]], market: str) -> List[Dict[str, Any]]:
        """Normalize raw Odds API data into flat prop dictionaries."""
        props: List[Dict[str, Any]] = []
        for game in payload:
            home = game.get("home_team")
            away = game.get("away_team")
            for bookmaker in game.get("bookmakers", []):
                book_name = bookmaker.get("title")
                for market_block in bookmaker.get("markets", []):
                    if market_block.get("key") != market:
                        continue
                    for outcome in market_block.get("outcomes", []):
                        props.append(
                            {
                                "player": outcome.get("name"),
                                "prop_type": market,
                                "line": outcome.get("point"),
                                "odds": outcome.get("price"),
                                "bookmaker": book_name,
                                "game": f"{away} at {home}",
                                "timestamp": datetime.now(timezone.utc).isoformat(),
                            }
                        )
        return props

    def _fetch_espn_games(self) -> List[Dict[str, Any]]:
        """Get high-level NFL game context from ESPN."""
        games: List[Dict[str, Any]] = []
        try:
            response = requests.get(self.sources.espn_scoreboard_url, timeout=10)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"⚠️  Unable to fetch ESPN scoreboard: {exc}")
            return games

        payload = response.json()
        for event in payload.get("events", []):
            competition = event.get("competitions", [{}])[0]
            competitors = competition.get("competitors", [])
            if len(competitors) < 2:
                continue

            home = competitors[0].get("team", {}).get("displayName")
            away = competitors[1].get("team", {}).get("displayName")

            games.append(
                {
                    "id": event.get("id"),
                    "name": event.get("name"),
                    "date": event.get("date"),
                    "status": event.get("status", {}).get("type", {}).get("description"),
                    "home_team": home,
                    "away_team": away,
                    "odds": competition.get("odds", []),
                }
            )

        print(f"✅ Retrieved {len(games)} upcoming games from ESPN")
        return games

    def _save_cache(self, payload: Dict[str, Any]) -> None:
        """Persist fetched data to the cache file."""

        with CACHE_PATH.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)
        print(f"💾 Cached {len(payload['props'])} props to {CACHE_PATH}")


# ----------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------
if __name__ == "__main__":
    fetcher = NFLPropsLiveFetcher()

    data = fetcher.load_cache()
    if data is None:
        print("🔄 Fetching live NFL props...")
        data = fetcher.fetch_all_props()

    prop_count = len(data.get("props", []))
    game_count = len(data.get("games", []))

    print(
        f"\n📊 Live data snapshot: {prop_count} props across {game_count} games"
    )
    if prop_count:
        for sample in data["props"][:5]:
            print(
                f"  • {sample.get('player')} | {sample.get('prop_type')} "
                f"{sample.get('line')} @ {sample.get('odds')}"
            )
