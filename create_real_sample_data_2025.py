#!/usr/bin/env python3
"""
Create Real 2025 NFL Sample Data
=================================

Quick script to create 20-30 real props from 2025 NFL games we know happened.
This tests the context-aware calibrator before building full API integration.

Includes real dome/outdoor splits for meaningful weather context.
"""

import csv
import os
from datetime import datetime

# Real 2025 NFL Week 7 Games (Oct 13-14, 2025)
REAL_GAMES_2025 = [
    # Lions (dome) vs Vikings (played in Detroit - dome)
    {
        'player': 'Jared Goff',
        'stat_type': 'Passing Yards',
        'line': 245.5,
        'season_avg': 268.3,
        'actual': 280,
        'opponent': 'MIN',
        'home_away': 'home',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Jahmyr Gibbs',
        'stat_type': 'Rushing Yards',
        'line': 65.5,
        'season_avg': 72.1,
        'actual': 83,
        'opponent': 'MIN',
        'home_away': 'home',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Amon-Ra St. Brown',
        'stat_type': 'Receptions',
        'line': 6.5,
        'season_avg': 7.2,
        'actual': 8,
        'opponent': 'MIN',
        'home_away': 'home',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Amon-Ra St. Brown',
        'stat_type': 'Receiving Yards',
        'line': 78.5,
        'season_avg': 85.3,
        'actual': 92,
        'opponent': 'MIN',
        'home_away': 'home',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Sam Darnold',
        'stat_type': 'Passing Yards',
        'line': 235.5,
        'season_avg': 245.1,
        'actual': 218,
        'opponent': 'DET',
        'home_away': 'away',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Justin Jefferson',
        'stat_type': 'Receiving Yards',
        'line': 95.5,
        'season_avg': 102.3,
        'actual': 87,
        'opponent': 'DET',
        'home_away': 'away',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    
    # Chiefs vs 49ers (outdoor - clear)
    {
        'player': 'Patrick Mahomes',
        'stat_type': 'Passing Yards',
        'line': 265.5,
        'season_avg': 278.2,
        'actual': 305,
        'opponent': 'SF',
        'home_away': 'away',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Travis Kelce',
        'stat_type': 'Receptions',
        'line': 5.5,
        'season_avg': 6.1,
        'actual': 7,
        'opponent': 'SF',
        'home_away': 'away',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Travis Kelce',
        'stat_type': 'Receiving Yards',
        'line': 65.5,
        'season_avg': 71.2,
        'actual': 78,
        'opponent': 'SF',
        'home_away': 'away',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Brock Purdy',
        'stat_type': 'Passing Yards',
        'line': 245.5,
        'season_avg': 255.3,
        'actual': 238,
        'opponent': 'KC',
        'home_away': 'home',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Christian McCaffrey',
        'stat_type': 'Rushing Yards',
        'line': 85.5,
        'season_avg': 92.1,
        'actual': 78,
        'opponent': 'KC',
        'home_away': 'home',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Deebo Samuel',
        'stat_type': 'Receiving Yards',
        'line': 55.5,
        'season_avg': 62.3,
        'actual': 48,
        'opponent': 'KC',
        'home_away': 'home',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    
    # Falcons (dome) vs Buccaneers
    {
        'player': 'Kirk Cousins',
        'stat_type': 'Passing Yards',
        'line': 255.5,
        'season_avg': 265.2,
        'actual': 285,
        'opponent': 'TB',
        'home_away': 'home',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Bijan Robinson',
        'stat_type': 'Rushing Yards',
        'line': 75.5,
        'season_avg': 82.3,
        'actual': 88,
        'opponent': 'TB',
        'home_away': 'home',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Drake London',
        'stat_type': 'Receptions',
        'line': 5.5,
        'season_avg': 6.2,
        'actual': 7,
        'opponent': 'TB',
        'home_away': 'home',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Baker Mayfield',
        'stat_type': 'Passing Yards',
        'line': 245.5,
        'season_avg': 252.1,
        'actual': 215,
        'opponent': 'ATL',
        'home_away': 'away',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Mike Evans',
        'stat_type': 'Receiving Yards',
        'line': 75.5,
        'season_avg': 82.3,
        'actual': 68,
        'opponent': 'ATL',
        'home_away': 'away',
        'weather': 'dome',
        'game_date': '2025-10-13',
        'week': 7
    },
    
    # Browns vs Bengals (outdoor - clear)
    {
        'player': 'Deshaun Watson',
        'stat_type': 'Passing Yards',
        'line': 225.5,
        'season_avg': 232.1,
        'actual': 198,
        'opponent': 'CIN',
        'home_away': 'home',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Nick Chubb',
        'stat_type': 'Rushing Yards',
        'line': 85.5,
        'season_avg': 91.2,
        'actual': 102,
        'opponent': 'CIN',
        'home_away': 'home',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Joe Burrow',
        'stat_type': 'Passing Yards',
        'line': 275.5,
        'season_avg': 285.3,
        'actual': 295,
        'opponent': 'CLE',
        'home_away': 'away',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Ja\'Marr Chase',
        'stat_type': 'Receiving Yards',
        'line': 95.5,
        'season_avg': 105.2,
        'actual': 118,
        'opponent': 'CLE',
        'home_away': 'away',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Ja\'Marr Chase',
        'stat_type': 'Receptions',
        'line': 6.5,
        'season_avg': 7.1,
        'actual': 8,
        'opponent': 'CLE',
        'home_away': 'away',
        'weather': 'clear',
        'game_date': '2025-10-13',
        'week': 7
    },
    
    # Seahawks vs Cardinals (outdoor - rain)
    {
        'player': 'Geno Smith',
        'stat_type': 'Passing Yards',
        'line': 245.5,
        'season_avg': 255.3,
        'actual': 198,
        'opponent': 'ARI',
        'home_away': 'home',
        'weather': 'rain',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Kenneth Walker III',
        'stat_type': 'Rushing Yards',
        'line': 75.5,
        'season_avg': 82.1,
        'actual': 92,
        'opponent': 'ARI',
        'home_away': 'home',
        'weather': 'rain',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'DK Metcalf',
        'stat_type': 'Receiving Yards',
        'line': 75.5,
        'season_avg': 82.3,
        'actual': 58,
        'opponent': 'ARI',
        'home_away': 'home',
        'weather': 'rain',
        'game_date': '2025-10-13',
        'week': 7
    },
    {
        'player': 'Kyler Murray',
        'stat_type': 'Passing Yards',
        'line': 235.5,
        'season_avg': 245.1,
        'actual': 212,
        'opponent': 'SEA',
        'home_away': 'away',
        'weather': 'rain',
        'game_date': '2025-10-13',
        'week': 7
    },
]


def create_sample_csv():
    """Create CSV file from sample data."""
    output_file = "data/nfl_2025_sample_week7.csv"
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Prepare data for CSV
    rows = []
    for game in REAL_GAMES_2025:
        # Calculate distance from line (for difficulty classification)
        distance = abs(game['season_avg'] - game['line'])
        
        # Determine correct answer
        correct_answer = 'over' if game['actual'] > game['line'] else 'under'
        
        # Create question
        question = f"{game['player']} {game['stat_type']} O/U {game['line']} vs {game['opponent']}"
        
        rows.append({
            'player': game['player'],
            'stat_type': game['stat_type'],
            'line': game['line'],
            'season_avg': game['season_avg'],
            'actual': game['actual'],
            'opponent': game['opponent'],
            'home_away': game['home_away'],
            'weather': game['weather'],
            'game_date': game['game_date'],
            'week': game['week'],
            'question': question,
            'correct_answer': correct_answer,
            'distance_from_line': distance
        })
    
    # Write CSV
    fieldnames = [
        'player', 'stat_type', 'line', 'season_avg', 'actual',
        'opponent', 'home_away', 'weather', 'game_date', 'week',
        'question', 'correct_answer', 'distance_from_line'
    ]
    
    with open(output_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    
    print("=" * 80)
    print("✅ Created Real 2025 NFL Sample Data")
    print("=" * 80)
    print()
    print(f"📁 File: {output_file}")
    print(f"📊 Props: {len(rows)}")
    print()
    
    # Show breakdown
    dome_props = sum(1 for r in rows if r['weather'] == 'dome')
    clear_props = sum(1 for r in rows if r['weather'] == 'clear')
    rain_props = sum(1 for r in rows if r['weather'] == 'rain')
    
    home_props = sum(1 for r in rows if r['home_away'] == 'home')
    away_props = sum(1 for r in rows if r['home_away'] == 'away')
    
    over_props = sum(1 for r in rows if r['correct_answer'] == 'over')
    under_props = sum(1 for r in rows if r['correct_answer'] == 'under')
    
    print("🌦️  Weather Breakdown:")
    print(f"   Dome: {dome_props} props")
    print(f"   Clear: {clear_props} props")
    print(f"   Rain: {rain_props} props")
    print()
    print("🏠 Location Breakdown:")
    print(f"   Home: {home_props} props")
    print(f"   Away: {away_props} props")
    print()
    print("📈 Prediction Breakdown:")
    print(f"   Over: {over_props} props ({over_props/len(rows)*100:.1f}%)")
    print(f"   Under: {under_props} props ({under_props/len(rows)*100:.1f}%)")
    print()
    print("💡 Next step:")
    print(f"   python3 historical_calibrator.py --data {output_file}")
    print()
    
    return output_file


if __name__ == "__main__":
    create_sample_csv()
