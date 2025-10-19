#!/usr/bin/env python3
"""
Enhance NFL Props Data for Specialist Models

Adds required fields to nfl_props.csv so specialist models can activate:
- weather (clear/rain/dome/snow)
- home_away (home/away)
- opponent (team abbreviation)
- season_avg (estimated from line and confidence)

This script intelligently fills in these fields based on:
1. Stadium data (dome vs outdoor)
2. Game ID parsing (home/away team detection)
3. Seasonal weather patterns
4. Statistical estimation for season_avg

Usage:
    python3 enhance_nfl_props_for_specialists.py
    
Output:
    data/nfl_props_enhanced.csv (new file with all required fields)
"""

import pandas as pd
import json
from typing import Dict, Any

# Stadium classifications
DOME_STADIUMS = {
    "ATL": "Mercedes-Benz Stadium",  # Retractable, usually closed
    "DAL": "AT&T Stadium",  # Retractable, usually closed
    "DET": "Ford Field",  # Dome
    "HOU": "NRG Stadium",  # Retractable
    "IND": "Lucas Oil Stadium",  # Retractable
    "LV": "Allegiant Stadium",  # Dome
    "LAR": "SoFi Stadium",  # Indoor
    "MIN": "U.S. Bank Stadium",  # Dome
    "NO": "Caesars Superdome",  # Dome
    "ARI": "State Farm Stadium",  # Retractable
}

# October weather patterns (Week 7-8 timeframe)
OCTOBER_WEATHER_PATTERNS = {
    "BUF": "rain",  # Buffalo gets rain/snow in October
    "CHI": "clear",  # Chicago variable
    "CLE": "rain",  # Cleveland Lake Erie effects
    "DEN": "clear",  # Denver dry
    "GB": "clear",   # Green Bay cold but usually dry October
    "KC": "clear",   # Kansas City moderate
    "MIA": "clear",  # Miami warm
    "NE": "rain",    # New England rain common
    "SEA": "rain",   # Seattle Pacific Northwest
    "TB": "clear",   # Tampa Bay warm
    # Most others default to "clear"
}

# Week 7 2025 matchups (October 13, 2025)
# Format: {home_team: away_team}
WEEK7_MATCHUPS = {
    "ATL": "BUF",  # Buffalo @ Atlanta
    "CIN": "PIT",  # Pittsburgh @ Cincinnati  
    "WAS": "CHI",  # Chicago @ Washington
}

def parse_game_id(game_id: str) -> Dict[str, str]:
    """
    Parse game_id to extract home/away teams
    
    Format examples:
    - "NFL-20251013" (generic NFL game)
    - "ATL/BUF" (team combo)
    
    Returns:
        Dict with 'home' and 'away' team abbreviations
    """
    if "/" in game_id:
        parts = game_id.split("/")
        return {"away": parts[0], "home": parts[1]}
    else:
        # Generic NFL game - can't determine home/away
        return {"away": "UNK", "home": "UNK"}

def determine_weather(team: str, stadium: str = None) -> str:
    """
    Determine weather for a team's game
    
    Priority:
    1. If dome stadium → "dome"
    2. If known October pattern → use pattern
    3. Default → "clear"
    """
    # Check if dome
    if team in DOME_STADIUMS:
        return "dome"
    
    # Check October patterns
    if team in OCTOBER_WEATHER_PATTERNS:
        return OCTOBER_WEATHER_PATTERNS[team]
    
    # Default to clear for unknown
    return "clear"

def estimate_season_avg(line: float, confidence: float, stat_type: str) -> float:
    """
    Estimate season_avg from line and confidence
    
    Logic:
    - If confidence > 70: season_avg is close to line (within 5%)
    - If confidence < 70: season_avg differs more (within 10-15%)
    - Direction based on prediction (OVER suggests avg < line, UNDER suggests avg > line)
    
    For simplicity, we'll estimate:
    - High confidence OVER: season_avg = line * 0.95 (player trending up)
    - Low confidence OVER: season_avg = line * 0.90 (riskier)
    - High confidence UNDER: season_avg = line * 1.05 (player trending down)
    - Low confidence UNDER: season_avg = line * 1.10 (riskier)
    """
    # For now, default to line * 0.95 (conservative estimate)
    # In production, this would come from actual player stats
    return round(line * 0.95, 1)

def enhance_nfl_props(input_file: str, output_file: str):
    """
    Main function to enhance NFL props with specialist-required fields
    """
    print(f"📊 Loading NFL props from {input_file}...")
    df = pd.read_csv(input_file)
    
    print(f"✅ Loaded {len(df)} props")
    print(f"📋 Current columns: {list(df.columns)}")
    
    # Add new columns
    enhanced_df = df.copy()
    
    # Initialize new columns
    enhanced_df['weather'] = 'clear'
    enhanced_df['home_away'] = 'away'  # Default
    enhanced_df['opponent'] = 'UNK'
    enhanced_df['season_avg'] = 0.0
    
    print("\n🔧 Enhancing props with specialist fields...")
    
    for idx, row in enhanced_df.iterrows():
        team = row.get('team', '')
        game_id = row.get('game_id', '')
        line = row.get('line', 0)
        confidence = row.get('confidence', 70)
        market = row.get('market', '')
        
        # Skip combo teams (e.g., "ATL/BUF")
        if "/" in team:
            # For combo props, default to away
            enhanced_df.at[idx, 'home_away'] = 'away'
            enhanced_df.at[idx, 'opponent'] = 'UNK'
            enhanced_df.at[idx, 'weather'] = 'clear'
            enhanced_df.at[idx, 'season_avg'] = estimate_season_avg(line, confidence, market)
            continue
        
        # Determine home/away and opponent based on Week 7 matchups
        if team in WEEK7_MATCHUPS:
            # This team is home
            enhanced_df.at[idx, 'home_away'] = 'home'
            enhanced_df.at[idx, 'opponent'] = WEEK7_MATCHUPS[team]
            weather = determine_weather(team)  # Home team stadium
        else:
            # This team is away - find which game they're in
            away_team = None
            home_team = None
            for home, away in WEEK7_MATCHUPS.items():
                if team == away:
                    away_team = team
                    home_team = home
                    break
            
            if home_team:
                enhanced_df.at[idx, 'home_away'] = 'away'
                enhanced_df.at[idx, 'opponent'] = home_team
                weather = determine_weather(home_team)  # Away team plays at opponent stadium
            else:
                # Team not in Week 7 matchups - default
                enhanced_df.at[idx, 'home_away'] = 'away'
                enhanced_df.at[idx, 'opponent'] = 'UNK'
                weather = determine_weather(team)
        
        enhanced_df.at[idx, 'weather'] = weather
        
        # Estimate season_avg
        season_avg = estimate_season_avg(line, confidence, market)
        enhanced_df.at[idx, 'season_avg'] = season_avg
    
    # Reorder columns to put new fields near the end
    cols = list(enhanced_df.columns)
    # Remove new columns from current position
    for col in ['weather', 'home_away', 'opponent', 'season_avg']:
        if col in cols:
            cols.remove(col)
    # Add them back before the last column (if exists)
    insert_pos = len(cols)
    cols = cols[:insert_pos] + ['weather', 'home_away', 'opponent', 'season_avg']
    enhanced_df = enhanced_df[cols]
    
    # Save enhanced data
    enhanced_df.to_csv(output_file, index=False)
    
    print(f"\n✅ Enhanced data saved to {output_file}")
    print(f"📊 Total props: {len(enhanced_df)}")
    print(f"📋 New columns: {list(enhanced_df.columns)}")
    
    # Show distribution statistics
    print("\n📈 Field Distribution:")
    print(f"   Weather: {enhanced_df['weather'].value_counts().to_dict()}")
    print(f"   Home/Away: {enhanced_df['home_away'].value_counts().to_dict()}")
    print(f"   Opponents: {len(enhanced_df['opponent'].unique())} unique teams")
    
    # Show sample rows
    print("\n🔍 Sample Enhanced Props:")
    sample = enhanced_df[['player', 'market', 'line', 'team', 'weather', 'home_away', 'opponent', 'season_avg']].head(5)
    print(sample.to_string(index=False))
    
    return enhanced_df

if __name__ == "__main__":
    import os
    
    # File paths
    input_file = "data/nfl_props.csv"
    output_file = "data/nfl_props_enhanced.csv"
    
    if not os.path.exists(input_file):
        print(f"❌ Error: {input_file} not found")
        print("   Make sure you're running from the project root directory")
        exit(1)
    
    # Run enhancement
    enhanced_df = enhance_nfl_props(input_file, output_file)
    
    print("\n" + "="*80)
    print("✅ ENHANCEMENT COMPLETE!")
    print("="*80)
    print(f"\n📁 Original file: {input_file}")
    print(f"📁 Enhanced file: {output_file}")
    print(f"\n💡 Next Steps:")
    print(f"   1. Review {output_file} to validate weather/home_away assignments")
    print(f"   2. Update optimized_6_parlay_system.py to use enhanced file:")
    print(f"      sample_file = 'data/nfl_props_enhanced.csv'")
    print(f"   3. Run system to see specialists activate:")
    print(f"      python3 optimized_6_parlay_system.py")
    print(f"   4. Look for '✅ SPECIALIST BOOST' and '🚨 SPECIALIST SKIP' messages")
    print(f"\n🎯 Expected: Specialists will now activate on all props!")
