"""Check what leagues PrizePicks actually returns"""
import requests
import json

session = requests.Session()
session.headers.update({
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    'Accept': 'application/json',
})

url = 'https://partner-api.prizepicks.com/projections'
response = session.get(url, params={'per_page': 1000}, timeout=15)

if response.status_code == 200:
    data = response.json()
    
    # Extract all leagues
    leagues_found = {}
    
    for item in data.get('included', []):
        if item.get('type') == 'league':
            league_id = item.get('id')
            league_name = item.get('attributes', {}).get('name', 'UNKNOWN')
            leagues_found[league_id] = league_name
    
    print("=" * 60)
    print("LEAGUES AVAILABLE ON PRIZEPICKS:")
    print("=" * 60)
    
    for league_id, league_name in leagues_found.items():
        print(f"  ID {league_id}: {league_name}")
    
    print(f"\nTotal leagues: {len(leagues_found)}")
    
    # Count props per league
    print("\n" + "=" * 60)
    print("PROPS PER LEAGUE:")
    print("=" * 60)
    
    league_counts = {}
    
    for proj in data.get('data', []):
        league_data = proj.get('relationships', {}).get('league', {}).get('data', {})
        league_id = league_data.get('id', 'UNKNOWN')
        league_name = leagues_found.get(league_id, f'ID_{league_id}')
        league_counts[league_name] = league_counts.get(league_name, 0) + 1
    
    for league, count in sorted(league_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {league}: {count} props")

else:
    print(f"❌ Status: {response.status_code}")
