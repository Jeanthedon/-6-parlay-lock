"""Debug single prop parsing"""
import requests

session = requests.Session()
session.headers.update({'User-Agent': 'Mozilla/5.0'})

response = session.get(
    'https://partner-api.prizepicks.com/projections',
    params={'league_id': 9, 'per_page': 10},
    timeout=15
)

data = response.json()

# Build maps
included = data.get('included', [])
players_map = {}
stats_map = {}
games_map = {}

for item in included:
    item_type = item.get('type', '')
    item_id = item.get('id', '')
    attrs = item.get('attributes', {})
    
    if item_type == 'new_player':
        players_map[item_id] = attrs
    elif item_type == 'stat_type':
        stats_map[item_id] = attrs
    elif item_type == 'game':
        games_map[item_id] = attrs

# Check first projection
proj = data.get('data', [])[0]
attrs = proj.get('attributes', {})
relationships = proj.get('relationships', {})

# Player
player_data = relationships.get('new_player', {}).get('data', {})
player_id = player_data.get('id', '')
player_info = players_map.get(player_id, {})

print("PLAYER INFO:")
print(f"  ID: {player_id}")
print(f"  Raw attributes: {player_info}")
print(f"  display_name: {player_info.get('display_name')}")

# Stat
stat_data = relationships.get('stat_type', {}).get('data', {})
stat_id = stat_data.get('id', '')
stat_info = stats_map.get(stat_id, {})

print("\nSTAT INFO:")
print(f"  ID: {stat_id}")
print(f"  Raw attributes: {stat_info}")
print(f"  stat_type: {stat_info.get('stat_type')}")

# Game
game_data = relationships.get('game', {}).get('data', {})
game_id = game_data.get('id', '')
game_info = games_map.get(game_id, {})

print("\nGAME INFO:")
print(f"  ID: {game_id}")
print(f"  Raw attributes: {game_info}")
print(f"  scheduled_at: {game_info.get('scheduled_at')}")

# Projection attributes
print("\nPROJECTION ATTRS:")
print(f"  line_score: {attrs.get('line_score')}")
