#!/usr/bin/env python3
"""
Generate context multipliers from historical 2025 NFL data
Analyzes weather and location performance to create calibration adjustments
"""

import pandas as pd
import json
from collections import defaultdict

def calculate_context_multipliers(csv_path):
    """Calculate weather and location multipliers from historical data"""
    
    # Load data
    df = pd.read_csv(csv_path)
    
    # Determine if prediction was correct
    def was_correct(row):
        if row['actual'] > row['line']:
            return row['correct_answer'] == 'over'
        elif row['actual'] < row['line']:
            return row['correct_answer'] == 'under'
        else:
            return False  # Push = incorrect for our purposes
    
    df['correct'] = df.apply(was_correct, axis=1)
    
    # Group by stat_type, weather, location
    context_stats = defaultdict(lambda: {
        'weather': defaultdict(lambda: {'correct': 0, 'total': 0}),
        'location': defaultdict(lambda: {'correct': 0, 'total': 0})
    })
    
    for _, row in df.iterrows():
        stat = row['stat_type']
        weather = row['weather']
        location = row['home_away']
        correct = row['correct']
        
        # Weather stats
        context_stats[stat]['weather'][weather]['total'] += 1
        if correct:
            context_stats[stat]['weather'][weather]['correct'] += 1
        
        # Location stats
        context_stats[stat]['location'][location]['total'] += 1
        if correct:
            context_stats[stat]['location'][location]['correct'] += 1
    
    # Calculate multipliers (baseline = 1.0, adjust based on performance)
    # Formula: If accuracy > 70% → boost (1.1-1.2), if < 50% → penalize (0.7-0.9)
    context_multipliers = {}
    
    for stat, contexts in context_stats.items():
        context_multipliers[stat] = {
            'weather': {},
            'location': {}
        }
        
        # Weather multipliers
        for weather, stats in contexts['weather'].items():
            if stats['total'] >= 1:  # At least 1 sample
                accuracy = (stats['correct'] / stats['total']) * 100
                
                if accuracy >= 80:
                    multiplier = 1.20
                elif accuracy >= 70:
                    multiplier = 1.15
                elif accuracy >= 60:
                    multiplier = 1.05
                elif accuracy >= 50:
                    multiplier = 1.00
                elif accuracy >= 40:
                    multiplier = 0.85
                elif accuracy >= 20:
                    multiplier = 0.65
                elif accuracy > 0:
                    multiplier = 0.50
                else:
                    multiplier = 0.30  # DANGER - 0% accuracy!
                
                context_multipliers[stat]['weather'][weather] = {
                    'multiplier': round(multiplier, 2),
                    'accuracy': round(accuracy, 1),
                    'correct': stats['correct'],
                    'total': stats['total']
                }
        
        # Location multipliers
        for location, stats in contexts['location'].items():
            if stats['total'] >= 1:
                accuracy = (stats['correct'] / stats['total']) * 100
                
                if accuracy >= 80:
                    multiplier = 1.15
                elif accuracy >= 70:
                    multiplier = 1.10
                elif accuracy >= 60:
                    multiplier = 1.05
                elif accuracy >= 50:
                    multiplier = 1.00
                elif accuracy >= 40:
                    multiplier = 0.90
                else:
                    multiplier = 0.75
                
                context_multipliers[stat]['location'][location] = {
                    'multiplier': round(multiplier, 2),
                    'accuracy': round(accuracy, 1),
                    'correct': stats['correct'],
                    'total': stats['total']
                }
    
    return context_multipliers

def merge_into_calibration_config(context_multipliers, config_path, output_path):
    """Merge context multipliers into existing calibration config"""
    
    # Load existing config
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    # Add context multipliers section
    config['context_multipliers'] = context_multipliers
    config['context_enabled'] = True
    config['version'] = '2.0'  # Updated version
    config['last_updated'] = pd.Timestamp.now().isoformat()
    
    # Save updated config
    with open(output_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✅ Context multipliers merged into {output_path}")
    print("\n📊 Context Multiplier Summary:")
    for stat, contexts in context_multipliers.items():
        print(f"\n{stat}:")
        print(f"  Weather:")
        for weather, data in contexts['weather'].items():
            print(f"    {weather:8s}: {data['multiplier']:.2f}x ({data['accuracy']:.1f}% accuracy, {data['correct']}/{data['total']})")
        print(f"  Location:")
        for location, data in contexts['location'].items():
            print(f"    {location:8s}: {data['multiplier']:.2f}x ({data['accuracy']:.1f}% accuracy, {data['correct']}/{data['total']})")

if __name__ == "__main__":
    csv_path = "data/nfl_2025_sample_week7.csv"
    config_path = "data/override/calibration_config.json"
    output_path = "data/override/calibration_config_v2.json"
    
    print("🔍 Analyzing 2025 NFL Week 7 context data...")
    context_multipliers = calculate_context_multipliers(csv_path)
    
    print("\n📝 Merging into calibration config...")
    merge_into_calibration_config(context_multipliers, config_path, output_path)
    
    print("\n✅ Context-aware calibration config ready!")
    print(f"📂 Saved to: {output_path}")
    print("\nNext steps:")
    print("1. Review data/override/calibration_config_v2.json")
    print("2. Update confidence_override_engine.py to use context multipliers")
    print("3. Test with main system")
