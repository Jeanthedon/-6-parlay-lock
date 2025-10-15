#!/usr/bin/env python3
"""
WEEKLY RESULTS JOB
Fetch Sunday/Monday NFL stats and update results database.

Usage: python3 scripts/weekly_results_job.py 20251012
"""

import sys
from datetime import datetime
from typing import Dict
from results_db import ResultsDB
from espn_stats_checker import ESPNStatsChecker


def main():
    date_str = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime('%Y%m%d')
    checker = ESPNStatsChecker()
    db = ResultsDB()

    scoreboard = checker.get_scoreboard(date_str)
    events = scoreboard.get('events', [])

    all_stats: Dict[str, Dict] = {}
    for event in events:
        game_id = event.get('id')
        game_data = checker.get_game_stats(game_id)
        player_stats = checker.extract_player_stats(game_data)
        # Attach game id to player entries
        for name, pdata in player_stats.items():
            pdata['game_id'] = game_id
        all_stats.update(player_stats)

    # For simplicity, persist top-line stats we parse
    updates = 0
    for player, pdata in all_stats.items():
        stats = pdata.get('stats', {})
        team = pdata.get('team_abbr') or pdata.get('team')
        for market_key, actual in stats.items():
            try:
                db.insert_result(
                    prediction_id=None,
                    row={
                        'player': player,
                        'team': team,
                        'market': market_key,
                        'line': None,
                        'recommendation': None,
                        'actual': actual,
                        'game_id': pdata.get('game_id'),
                        'event_date': date_str
                    }
                )
                updates += 1
            except Exception:
                continue

    summary = db.get_summary()
    print(f"✅ Weekly results job complete for {date_str}. Added {updates} results rows.")
    print(f"📊 DB Summary: {summary}")
    db.close()


if __name__ == '__main__':
    main()
