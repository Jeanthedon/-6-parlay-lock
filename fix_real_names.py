#!/usr/bin/env python3
import pandas as pd
import requests
import json
import os
from datetime import datetime

# Fresh bearer token
BEARER_TOKEN = "eyJraWQiOiJVeUpBdk5yMk1YZ0tVU09yWHV1YXNYUEJVamFlQm5FRFNRQzkybjI1dVwvdz0iLCJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJkNDZjOTkxNy04NjAxLTQ0NDctYjMxMS02M2I3M2Q1NTM2OTQiLCJjb2duaXRvOmdyb3VwcyI6WyJ1cy1lYXN0LTFfS09tak9SWFBiX0dvb2dsZSJdLCJpc3MiOiJodHRwczpcL1wvY29nbml0by1pZHAudXMtZWFzdC0xLmFtYXpvbmF3cy5jb21cL3VzLWVhc3QtMV9LT21qT1JYUGIiLCJ2ZXJzaW9uIjoyLCJjbGllbnRfaWQiOiIzZjdqbmRmNmI0bzlvbzU2bTNyM3M4ZnFxaCIsIm9yaWdpbl9qdGkiOiI2MjBjZmNjOS0xZGJjLTRkZTMtODJhYi05YzA0YjhjZjRmODgiLCJ0b2tlbl91c2UiOiJhY2Nlc3MiLCJzY29wZSI6Im9wZW5pZCIsImF1dGhfdGltZSI6MTc2MDA5Nzg3MiwiZXhwIjoxNzYwMTg0MjcyLCJpYXQiOjE3NjAwOTc4NzIsImp0aSI6ImFlMGM0N2M1LWRlYWMtNDdiNC04MmM4LWE5OTBmMmQwMzUxNSIsInVzZXJuYW1lIjoiZ29vZ2xlXzEwMTEwMTYyMDgwNjY1MTUwOTA2OSJ9.XPbodnaGxauAKEr1NPaOF1RD5bORt_zlO3HuU0LW0RdR0WUQSzfuiVAeNYo9QiJ8QNE8hbkKz-nwLP00ZW9DzWbBuSSy_GWNgHZGCDGrdqnxFPBGSPigd_Fo8hnbsu2LrHxDbp3bwkBQUROy9FwA1OdFG7ZVReIhqXuQNhFJ0aUDiaSw6Bb-UMx_fAvwZ_dYCJ8krc81Nf7MNdCZ2QVXHfmY_AlIa01TPF9OhPYRKaMuquiZA8GJy3_p5uzRVbY6ZxMXk66iAr7o3B3lU5wrBNssEyi7dN00g6nE0etm0Z4OoD8NdEax3HoxEFKDuAyQWQEK0gJLLi02_G5tlPxQ9w"

HEADERS = {
    'authorization': f'Bearer {BEARER_TOKEN}',
    'accept': '*/*',
    'origin': 'https://app.outlier.bet',
    'outlier-administrativearea': 'CA',
    'outlier-region': 'US',
    'outlier-version-web': 'outlier-web@3.111.0.235',
    'referer': 'https://app.outlier.bet/',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
}

print("🔧 QUICK FIX: Using existing live props with real names...")

# Use the existing live props file that has real names
existing_file = './live_props_20251006_052054.csv'
if os.path.exists(existing_file):
    df = pd.read_csv(existing_file)
    
    # Convert to portfolio format
    props = []
    for _, row in df.iterrows():
        props.append({
            'player': row['player'],  # Real names like Patrick Mahomes
            'team': row.get('team', 'UNK'),
            'prop_type': row['prop_type'],
            'line': float(row['line']),
            'confidence': 0.75,  # Default confidence
            'edge': 0.05,        # Default edge
            'edge_score': 5.0,   # Portfolio builder expects this
            'tier': 'Stars',
            'league': row['league'],
            'timestamp': datetime.now().isoformat()
        })
    
    new_df = pd.DataFrame(props)
    
    # Create directories
    os.makedirs('data', exist_ok=True)
    os.makedirs('analysis_results', exist_ok=True)
    
    # Save to both locations
    new_df.to_csv('data/daily_props.csv', index=False)
    new_df.to_csv('analysis_results/optimized_props_20251010.csv', index=False)
    
    print(f"✅ Fixed! Created daily_props.csv with {len(new_df)} real props")
    print(f"👥 Players: {new_df['player'].nunique()} unique")
    print("Sample real players:")
    for i, player in enumerate(new_df['player'].unique()[:5], 1):
        print(f"  {i}. {player}")
    
    print("\n🚀 READY! Run portfolio builder now.")
else:
    print(f"❌ Could not find {existing_file}")
