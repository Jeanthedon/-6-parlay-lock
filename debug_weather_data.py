import json
import os

# Path to the external data file
alt_dir = "/Users/jean/Library/Mobile Documents/com~apple~CloudDocs/PropSightNFL2D/data"
weather_file_path = os.path.join(alt_dir, "weather_data.json")

if not os.path.exists(weather_file_path):
    print(f"❌ ERROR: File not found at {weather_file_path}")
else:
    try:
        with open(weather_file_path, 'r') as f:
            data = json.load(f)
        
        if isinstance(data, list) and len(data) > 0:
            first_entry = data[0]
            print(f"✅ Successfully read file.")
            print(f"🔍 Keys of the first entry are: {list(first_entry.keys())}")
            if 'game_date' in first_entry:
                print(f"   'game_date' found! Sample: {first_entry['game_date']}")
            if 'game_id' in first_entry:
                print(f"   'game_id' found! Sample: {first_entry['game_id']}")

        else:
            print("⚠️  File is empty or not in the expected list format.")

    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")
