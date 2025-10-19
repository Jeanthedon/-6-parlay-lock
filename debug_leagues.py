"""Debug league relationships"""
import requests
import json

session = requests.Session()
session.headers.update({'User-Agent': 'Mozilla/5.0'})

response = session.get('https://partner-api.prizepicks.com/projections', params={'per_page': 1000}, timeout=15)
data = response.json()

# Build leagues map
leagues_map = {}
for item in data.get('included', []):
    if item.get('type') == 'league':
        league_id = item.get('id')
        league_name = item.get('attributes', {}).get('name', '')
        leagues_map[league_id] = league_name

# Check first 10 projections
print("FIRST 10 PROJECTIONS:")
print("=" * 80)

for i, proj in enumerate(data.get('data', [])[:10]):
    league_rel = proj.get('relationships', {}).get('league', {})
    league_data = league_rel.get('data', {})
    league_id = league_data.get('id', 'NO_ID')
    league_name = leagues_map.get(league_id, 'NOT_IN_MAP')
    
    player_rel = proj.get('relationships', {}).get('new_player', {})
    player_data = player_rel.get('data', {})
    
    print(f"\nProjection {i+1}:")
    print(f"  League ID: {league_id}")
    print(f"  League Name: {league_name}")
    print(f"  League upper: {league_name.upper()}")
    print(f"  Is NFL?: {league_name.upper() == 'NFL'}")
