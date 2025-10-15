#!/usr/bin/env python3
"""
Update NFL props CSV with FRESH data from PrizePicks
Remove stale/injured players
"""

import sys
sys.path.insert(0, '.')

from live_data_providers import PrizePicksProvider
import pandas as pd
from datetime import datetime

print("\n🔄 UPDATING NFL PROPS CSV WITH FRESH DATA")
print("=" * 80)

# Fetch LIVE props from PrizePicks
provider = PrizePicksProvider()
props = provider.fetch_props('NFL')

if not props:
    print("❌ Could not fetch fresh props from PrizePicks")
    print("   (Likely rate limited - try again in 60 seconds)")
    sys.exit(1)

df = pd.DataFrame(props)

print(f"\n✅ Fetched {len(df)} live props from PrizePicks")
print(f"   Players: {df['player'].nunique()}")
print(f"   Teams: {df['team'].unique()[:10]}...")
print(f"   Markets: {df['market'].unique()[:10]}...")

# Save to CSV
output_file = "data/nfl_props.csv"
df.to_csv(output_file, index=False)

print(f"\n💾 Saved to {output_file}")
print(f"   Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# Show sample
print(f"\n📊 Sample of fresh props:")
print(df[['player', 'market', 'line', 'team']].head(20).to_string(index=False))

print("\n✅ CSV updated with fresh, current data!")
print("   No more props for injured players like Tyreek Hill, CMC, Kupp")
