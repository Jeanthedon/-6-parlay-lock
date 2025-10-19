#!/usr/bin/env python3
"""
Quick manual props entry for this weekend (Oct 19-20)
Generates template CSV for easy editing
"""

import pandas as pd
from datetime import datetime

# Common Week 7 games (Oct 19-20, 2025)
games = {
    'NFL-20251020': [
        ('Patrick Mahomes', 'pass yards', 285.5, 75, 'KC'),
        ('Travis Kelce', 'receptions', 4.5, 78, 'KC'),
        ('Christian McCaffrey', 'rush yards', 75.5, 80, 'SF'),
        ('Deebo Samuel', 'receiving yards', 55.5, 72, 'SF'),
        ('CeeDee Lamb', 'receptions', 6.5, 77, 'DAL'),
        ('Dak Prescott', 'pass yards', 275.5, 73, 'DAL'),
        ('Amon-Ra St. Brown', 'receptions', 7.5, 82, 'DET'),
        ('Jared Goff', 'pass tds', 1.5, 70, 'DET'),
        ('Lamar Jackson', 'pass+rush yds', 280.5, 78, 'BAL'),
        ('Mike Evans', 'receiving yards', 65.5, 74, 'TB'),
        ('Joe Burrow', 'pass yards', 265.5, 71, 'CIN'),
        ('Ja\'Marr Chase', 'receptions', 5.5, 76, 'CIN'),
        ('Tyreek Hill', 'receiving yards', 75.5, 79, 'MIA'),
        ('De\'Von Achane', 'rush+rec yds', 85.5, 73, 'MIA'),
        ('Justin Jefferson', 'receptions', 6.5, 81, 'MIN'),
        ('Sam Darnold', 'pass yards', 245.5, 68, 'MIN'),
        ('Kyler Murray', 'pass+rush yds', 265.5, 72, 'ARI'),
        ('Marvin Harrison Jr', 'receiving yards', 60.5, 74, 'ARI'),
        ('Bijan Robinson', 'rush yards', 70.5, 76, 'ATL'),
        ('DK Metcalf', 'receptions', 5.5, 73, 'SEA'),
    ],
    'NFL-20251021': [
        ('Josh Allen', 'pass tds', 2.5, 77, 'BUF'),
        ('James Cook', 'rush yards', 65.5, 74, 'BUF'),
        ('Stefon Diggs', 'receptions', 5.5, 75, 'BUF'),
        ('Russell Wilson', 'pass yards', 245.5, 69, 'PIT'),
        ('George Pickens', 'receiving yards', 55.5, 71, 'PIT'),
    ]
}

# Build props list
props = []
for game_id, game_props in games.items():
    for player, market, line, confidence, team in game_props:
        props.append({
            'player': player,
            'market': market,
            'line': line,
            'confidence': confidence,
            'team': team,
            'game_id': game_id,
            'prediction': 'OVER'  # System will balance these
        })

# Create DataFrame
df = pd.DataFrame(props)

# Save
output_file = 'data/nfl_props_WEEK7_template.csv'
df.to_csv(output_file, index=False)

print(f"✅ Created template with {len(df)} props")
print(f"📁 Saved to: {output_file}")
print("\n📝 Next steps:")
print("1. Review/edit the template")
print("2. Copy to data/nfl_props.csv when ready:")
print(f"   cp {output_file} data/nfl_props.csv")
print("3. Run system:")
print("   python3 GitHub/optimized_6_parlay_system.py")
