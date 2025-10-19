#!/usr/bin/env python3
"""
Generate accurate context multipliers from historical calibration results
Uses the system's prediction accuracy (not just CSV actuals)
"""

import json
import pandas as pd

def load_calibration_results():
    """Load the most recent historical calibration results"""
    # Try to find the most recent results file
    import os
    import glob
    
    results_files = glob.glob("data/historical_calibration_results_*.json")
    if results_files:
        # Sort by timestamp (filename ends with YYYYMMDD_HHMMSS.json)
        results_path = sorted(results_files)[-1]
        print(f"📂 Using calibration file: {results_path}")
    else:
        results_path = "data/historical_calibration_results_20251018_212114.json"
        print(f"⚠️ Using default file: {results_path}")
    
    with open(results_path, 'r') as f:
        return json.load(f)

def extract_context_accuracy(results):
    """Extract accuracy by stat_type, weather, and location from calibration results"""
    
    context_stats = {}
    
    for question in results['questions']:
        stat_type = question['stat']
        weather = question['weather']
        location = question['home_away']
        
        # Compare system prediction to actual result
        system_pred = question['system_prediction']
        actual_result = question['correct']
        is_correct = (system_pred == actual_result.upper())
        
        # Initialize stat type if not exists
        if stat_type not in context_stats:
            context_stats[stat_type] = {
                'weather': {},
                'location': {}
            }
        
        # Weather stats
        if weather not in context_stats[stat_type]['weather']:
            context_stats[stat_type]['weather'][weather] = {'correct': 0, 'total': 0}
        context_stats[stat_type]['weather'][weather]['total'] += 1
        if is_correct:
            context_stats[stat_type]['weather'][weather]['correct'] += 1
        
        # Location stats
        if location not in context_stats[stat_type]['location']:
            context_stats[stat_type]['location'][location] = {'correct': 0, 'total': 0}
        context_stats[stat_type]['location'][location]['total'] += 1
        if is_correct:
            context_stats[stat_type]['location'][location]['correct'] += 1
    
    return context_stats

def calculate_multiplier(accuracy, sample_size):
    """Calculate multiplier based on accuracy and sample size"""
    
    # For very small samples (<3), be conservative
    if sample_size < 3:
        if accuracy >= 67:
            return 1.10  # Modest boost
        elif accuracy >= 50:
            return 1.00  # Neutral
        else:
            return 0.85  # Modest penalty
    
    # For larger samples (3+), use full scale
    if accuracy >= 80:
        return 1.20  # Strong boost
    elif accuracy >= 70:
        return 1.15  # Good boost
    elif accuracy >= 60:
        return 1.05  # Slight boost
    elif accuracy >= 50:
        return 1.00  # Neutral
    elif accuracy >= 40:
        return 0.85  # Penalty
    elif accuracy >= 20:
        return 0.65  # Strong penalty
    elif accuracy > 0:
        return 0.50  # Very strong penalty
    else:
        return 0.30  # DANGER - avoid!

def generate_context_multipliers(context_stats):
    """Generate multipliers from context statistics"""
    
    multipliers = {}
    
    for stat_type, contexts in context_stats.items():
        multipliers[stat_type] = {
            'weather': {},
            'location': {}
        }
        
        # Weather multipliers
        for weather, stats in contexts['weather'].items():
            if stats['total'] > 0:
                accuracy = (stats['correct'] / stats['total']) * 100
                mult = calculate_multiplier(accuracy, stats['total'])
                
                multipliers[stat_type]['weather'][weather] = {
                    'multiplier': round(mult, 2),
                    'accuracy': round(accuracy, 1),
                    'correct': stats['correct'],
                    'total': stats['total'],
                    'sample_warning': stats['total'] < 3
                }
        
        # Location multipliers
        for location, stats in contexts['location'].items():
            if stats['total'] > 0:
                accuracy = (stats['correct'] / stats['total']) * 100
                mult = calculate_multiplier(accuracy, stats['total'])
                
                multipliers[stat_type]['location'][location] = {
                    'multiplier': round(mult, 2),
                    'accuracy': round(accuracy, 1),
                    'correct': stats['correct'],
                    'total': stats['total'],
                    'sample_warning': stats['total'] < 3
                }
    
    return multipliers

if __name__ == "__main__":
    print("🔍 Loading historical calibration results...")
    results = load_calibration_results()
    
    print(f"✅ Loaded {len(results['questions'])} questions")
    
    # Calculate overall accuracy
    total = len(results['questions'])
    correct = sum(1 for q in results['questions'] 
                  if q['system_prediction'] == q['correct'].upper())
    overall_accuracy = (correct / total) * 100
    print(f"   System accuracy: {overall_accuracy:.1f}%")
    
    print("\n📊 Extracting context accuracy...")
    context_stats = extract_context_accuracy(results)
    
    print("\n🧮 Calculating multipliers...")
    multipliers = generate_context_multipliers(context_stats)
    
    # Create output
    output = {
        "version": "2.1",
        "source": "2025 NFL Week 7 System Predictions (Expanded)",
        "last_updated": pd.Timestamp.now().isoformat(),
        "overall_accuracy": overall_accuracy,
        "sample_size": len(results['questions']),
        "context_multipliers": multipliers,
        "usage_notes": [
            "Based on SYSTEM PREDICTIONS vs actual results (not just CSV data)",
            "Multipliers below 0.50 = DANGER ZONE (avoid or reduce stake)",
            "Multipliers 0.85-1.05 = Neutral adjustment",
            "Multipliers above 1.15 = Strong boost (prioritize)",
            "sample_warning=true = Less than 3 samples (use caution)",
            "Missing context = use 1.0 (no adjustment)"
        ]
    }
    
    output_path = "data/override/context_multipliers_manual.json"
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\n✅ Saved to {output_path}")
    
    # Print summary
    print("\n📊 Context Multiplier Summary:")
    print("=" * 100)
    
    for stat_type in sorted(multipliers.keys()):
        print(f"\n{stat_type}:")
        
        # Weather
        print("  Weather:")
        for weather, data in multipliers[stat_type]['weather'].items():
            emoji = "🚨" if data['multiplier'] <= 0.50 else "⚠️" if data['multiplier'] <= 0.85 else "✅" if data['multiplier'] >= 1.15 else "➡️"
            warning = " ⚠️ SMALL SAMPLE" if data['sample_warning'] else ""
            print(f"    {emoji} {weather:8s}: {data['multiplier']:.2f}x ({data['accuracy']:5.1f}% accuracy, {data['correct']}/{data['total']}){warning}")
        
        # Location
        print("  Location:")
        for location, data in multipliers[stat_type]['location'].items():
            emoji = "🚨" if data['multiplier'] <= 0.50 else "⚠️" if data['multiplier'] <= 0.85 else "✅" if data['multiplier'] >= 1.15 else "➡️"
            warning = " ⚠️ SMALL SAMPLE" if data['sample_warning'] else ""
            print(f"    {emoji} {location:8s}: {data['multiplier']:.2f}x ({data['accuracy']:5.1f}% accuracy, {data['correct']}/{data['total']}){warning}")
    
    print("\n" + "=" * 100)
    print("✅ Context multipliers ready!")
    print("\n🎯 Key Findings:")
    
    # Find danger zones
    dangers = []
    boosts = []
    
    for stat_type, contexts in multipliers.items():
        for weather, data in contexts['weather'].items():
            if data['multiplier'] <= 0.50 and data['total'] >= 2:
                dangers.append(f"{stat_type} in {weather} ({data['accuracy']:.0f}%)")
            elif data['multiplier'] >= 1.15 and data['total'] >= 3:
                boosts.append(f"{stat_type} in {weather} ({data['accuracy']:.0f}%)")
        
        for location, data in contexts['location'].items():
            if data['multiplier'] <= 0.50 and data['total'] >= 3:
                dangers.append(f"{stat_type} {location} ({data['accuracy']:.0f}%)")
            elif data['multiplier'] >= 1.15 and data['total'] >= 3:
                boosts.append(f"{stat_type} {location} ({data['accuracy']:.0f}%)")
    
    if dangers:
        print("\n🚨 DANGER ZONES (Avoid):")
        for d in dangers[:5]:
            print(f"   - {d}")
    
    if boosts:
        print("\n✅ BOOST ZONES (Target):")
        for b in boosts[:5]:
            print(f"   - {b}")
