#!/usr/bin/env python3
"""Quick check of PrizePicks API"""

import requests
import json

print("🔍 Checking PrizePicks API...\n")

# Fetch all projections
headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
r = requests.get('https://api.prizepicks.com/projections', headers=headers, timeout=30)
print(f"Response size: {len(r.content) / 1024 / 1024:.1f} MB")
data = r.json()

# Check leagues
leagues = {}
for item in data.get('included', []):
    if item.get('type') == 'league':
        lid = item.get('id')
        lname = item.get('attributes', {}).get('name', 'Unknown')
        leagues[lid] = lname

print("Available leagues:")
for lid, lname in sorted(leagues.items()):
    print(f"  ID {lid}: {lname}")

# Count projections by league
from collections import defaultdict
proj_by_league = defaultdict(int)

for proj in data.get('data', []):
    rel = proj.get('relationships', {})
    league_rel = rel.get('league', {}).get('data', {})
    league_id = league_rel.get('id')
    if league_id:
        proj_by_league[league_id] += 1

print("\nProjections by league:")
for lid, count in sorted(proj_by_league.items(), key=lambda x: -x[1]):
    lname = leagues.get(lid, 'Unknown')
    print(f"  {lname} (ID {lid}): {count} projections")
