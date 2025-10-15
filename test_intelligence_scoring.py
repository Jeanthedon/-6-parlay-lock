#!/usr/bin/env python3
"""
Debug script to see what scores the intelligence engine is assigning
"""
import sys
sys.path.append('core/intelligence')
from core.intelligence.prop_intelligence_engine import analyze_prop

# Sample prop with typical data
sample_prop = {
    'player': 'Patrick Mahomes',
    'team': 'KC',
    'opponent': 'NO',
    'stat_type': 'Passing TDs',
    'line': 1.5,
    'model_projection': 2.1,  # Projection > line → OVER lean
    'std_dev': 0.55,  # Medium volatility
    'recent_hit_rate': 0.65,  # Decent form
    'games_tracked': 5,
    'opponent_stats': {
        'pass_def_rank': 28,  # Weak pass defense
        'qb_pressure_rank': 20
    },
    'featured': True,
    'placement': 'high',
    'news': '',
    'line_movement': 0.0
}

result = analyze_prop(sample_prop)

print("🧪 INTELLIGENCE ENGINE TEST")
print("=" * 80)
print(f"Player: {result['player']}")
print(f"Prop: {result['stat_type']} {result['line']}")
print(f"Model: {result['model_projection']}")
print(f"")
print(f"📊 SCORING:")
print(f"  Score: {result['score']}")
print(f"  Tier: {result['tier']}")
print(f"  Lean: {result['lean']}")
print(f"")
print(f"🔍 REASONS:")
for reason in result['reasons']:
    print(f"  • {reason}")
print(f"")
print(f"📋 TAGS:")
for category, tags in result['tags'].items():
    if tags:
        print(f"  {category}: {', '.join(tags)}")
