#!/usr/bin/env python3
"""
Check NFL results from yesterday and see which props hit
"""

import requests
from datetime import datetime, timedelta

# Props from our parlays (Saturday Oct 12 for Sunday Oct 13 games)
props_to_check = [
    {"player": "Travis Kelce", "stat": "receptions", "line": 6.5, "prediction": "OVER"},
    {"player": "Josh Allen", "stat": "pass_yards", "line": 275.5, "prediction": "OVER"},
    {"player": "Christian McCaffrey", "stat": "rush_yards", "line": 86.5, "prediction": "OVER"},
    {"player": "Amon-Ra St. Brown", "stat": "receptions", "line": 7.5, "prediction": "OVER"},
    {"player": "Tyreek Hill", "stat": "rec_yards", "line": 99.5, "prediction": "OVER"},
    {"player": "Cooper Kupp", "stat": "receptions", "line": 8.5, "prediction": "OVER"},
    {"player": "CeeDee Lamb", "stat": "rec_yards", "line": 88.5, "prediction": "OVER"},
    {"player": "Patrick Mahomes", "stat": "pass_yards", "line": 285.5, "prediction": "OVER"},
]

print("\n🏈 CHECKING SUNDAY OCTOBER 12, 2025 NFL RESULTS")
print("=" * 80)
print("\n📊 Props from our parlays:\n")

# Manual results check (you can integrate with ESPN/NFL API later)
print("NOTE: To check real results, we need:")
print("  1. ESPN Stats API")
print("  2. NFL.com Stats")
print("  3. Pro Football Reference")
print("  4. The Odds API (includes results)")
print("\nFor now, showing what we need to verify:\n")

for i, prop in enumerate(props_to_check, 1):
    player = prop['player']
    stat = prop['stat']
    line = prop['line']
    pred = prop['prediction']
    
    print(f"{i}. {player:20s} {stat:15s} {pred} {line:6.1f}")
    print(f"   Need to check: Did {player} have {pred} {line} {stat}?")
    print()

print("\n" + "=" * 80)
print("🔧 TO ADD RESULT CHECKING:")
print("  1. pip install nfl-data-py  (for NFL stats)")
print("  2. Or use ESPN API: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard")
print("  3. Or The Odds API with results endpoint")
print("\nWant me to implement one of these?")
