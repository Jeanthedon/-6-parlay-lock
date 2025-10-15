#!/usr/bin/env python3
import pandas as pd
import numpy as np
from io import StringIO

# Your real data with REAL player names
data = """player,market,line,confidence,edge,edge_score,tier,team,opponent,home_away,book,sport,date
Christopher Morel,hits,1.0,0.72,0.196,0.196,Stars,CHC,MIL,home,DraftKings,MLB,2025-10-10
Christopher Morel,home_runs,0.5,0.68,0.156,0.156,Yellow,CHC,MIL,home,PrizePicks,MLB,2025-10-10
Christopher Morel,rbi,1.5,0.74,0.216,0.216,Stars,CHC,MIL,away,Underdog,MLB,2025-10-10
Christopher Morel,runs,1.0,0.71,0.186,0.186,Stars,CHC,MIL,away,DraftKings,MLB,2025-10-10
Christopher Morel,total_bases,2.0,0.76,0.236,0.236,Stars,CHC,MIL,home,Underdog,MLB,2025-10-10
Cody Bellinger,hits,0.5,0.75,0.226,0.226,Stars,CHC,MIL,home,PrizePicks,MLB,2025-10-10
Cody Bellinger,home_runs,0.5,0.67,0.146,0.146,Yellow,CHC,MIL,away,PrizePicks,MLB,2025-10-10
Cody Bellinger,rbi,1.5,0.73,0.206,0.206,Stars,CHC,MIL,away,DraftKings,MLB,2025-10-10
Cody Bellinger,runs,1.5,0.69,0.166,0.166,Yellow,CHC,MIL,home,PrizePicks,MLB,2025-10-10
Cody Bellinger,total_bases,2.0,0.77,0.246,0.246,Stars,CHC,MIL,away,PrizePicks,MLB,2025-10-10
Ian Happ,hits,0.5,0.74,0.216,0.216,Stars,CHC,MIL,away,Underdog,MLB,2025-10-10
Ian Happ,home_runs,0.5,0.66,0.136,0.136,Yellow,CHC,MIL,home,PrizePicks,MLB,2025-10-10
Ian Happ,rbi,0.5,0.71,0.186,0.186,Stars,CHC,MIL,away,PrizePicks,MLB,2025-10-10
Ian Happ,runs,1.5,0.72,0.196,0.196,Stars,CHC,MIL,away,DraftKings,MLB,2025-10-10
Ian Happ,total_bases,2.0,0.75,0.226,0.226,Stars,CHC,MIL,away,PrizePicks,MLB,2025-10-10
Javier Assad,home_runs,0.5,0.65,0.126,0.126,Yellow,CHC,MIL,home,DraftKings,MLB,2025-10-10
Javier Assad,pitching_outs,15.5,0.81,0.286,0.286,Elite,CHC,MIL,home,Underdog,MLB,2025-10-10
Javier Assad,pitching_outs,17.0,0.79,0.266,0.266,Stars,CHC,MIL,home,Underdog,MLB,2025-10-10
Javier Assad,pitching_outs,17.5,0.82,0.296,0.296,Elite,CHC,MIL,away,DraftKings,MLB,2025-10-10
Javier Assad,rbi,0.5,0.63,0.106,0.106,Yellow,CHC,MIL,home,DraftKings,MLB,2025-10-10
Justin Steele,hits,1.0,0.73,0.206,0.206,Stars,CHC,MIL,home,PrizePicks,MLB,2025-10-10
Justin Steele,pitching_outs,15.5,0.83,0.306,0.306,Elite,CHC,MIL,home,PrizePicks,MLB,2025-10-10
Justin Steele,strikeouts,7.5,0.85,0.326,0.326,Elite,CHC,MIL,away,DraftKings,MLB,2025-10-10
Justin Steele,strikeouts,3.5,0.78,0.256,0.256,Stars,CHC,MIL,home,PrizePicks,MLB,2025-10-10
Nico Hoerner,hits,1.5,0.71,0.186,0.186,Stars,CHC,MIL,away,PrizePicks,MLB,2025-10-10"""

print("🔄 Converting real player props to Mode Gearbox format...")

# Load data
df = pd.read_csv(StringIO(data))

# Create data directory if it doesn't exist
import os
os.makedirs('data', exist_ok=True)

# Save to the file the portfolio builder expects
df.to_csv('data/daily_props.csv', index=False)

print(f"✅ Converted {len(df)} props with REAL player names")
print(f"💾 Saved to: data/daily_props.csv")

print("\nREAL PLAYERS:")
for i, row in df.head(10).iterrows():
    print(f"{i+1:2d}. {row['player']:<20} {row['market']:<15} Line: {row['line']:>5} Conf: {row['confidence']*100:>4.1f}% Tier: {row['tier']}")

print(f"\n📊 Total props: {len(df)}")
print(f"👥 Unique players: {df['player'].nunique()}")
print("🚀 Ready for portfolio generation!")
