#!/usr/bin/env python3
"""
Test safeguards integration with sample plays
"""

import sys
sys.path.append('core/strategy')
from core.strategy.parlay_safeguards import ParlaySafeguards

# Simulate sample plays from the system
sample_plays = [
    {
        'player': 'Xavier Worthy',
        'prop_type': 'Rush+Rec TDs OVER',
        'matchup': 'KC vs NO',
        'confidence': 88,
        'edge': -236.0
    },
    {
        'player': 'Patrick Mahomes',
        'prop_type': 'Completions OVER',
        'matchup': 'KC vs NO',
        'confidence': 91,
        'edge': -13.8
    },
    {
        'player': 'Trevor Lawrence',
        'prop_type': 'Completions OVER',
        'matchup': 'JAX vs IND',
        'confidence': 92,
        'edge': -17.1
    },
    {
        'player': 'Travis Etienne',
        'prop_type': 'Receiving Yards OVER',
        'matchup': 'JAX vs IND',
        'confidence': 86,
        'edge': -13.0
    }
]

safeguards = ParlaySafeguards()

print("🧪 TESTING SAFEGUARDS WITH REAL SYSTEM DATA")
print("=" * 80)

# Test 1: 2-leg parlay, different games
print("\n1. TWO-LEG PARLAY - DIFFERENT GAMES")
print("-" * 80)
play1, play2 = sample_plays[0], sample_plays[2]
legs = [
    {
        'prop_type': play1['prop_type'],
        'game_id': play1['matchup'],
        'player_id': play1['player'],
        'confidence': play1['confidence'],
        'variance_class': safeguards.determine_variance_class(play1['prop_type'])
    },
    {
        'prop_type': play2['prop_type'],
        'game_id': play2['matchup'],
        'player_id': play2['player'],
        'confidence': play2['confidence'],
        'variance_class': safeguards.determine_variance_class(play2['prop_type'])
    }
]
result = safeguards.validate_parlay(legs)
print(f"  Players: {play1['player']} + {play2['player']}")
print(f"  Props: {play1['prop_type']} + {play2['prop_type']}")
print(f"  Games: {play1['matchup']} + {play2['matchup']}")
print(f"  Variance: {legs[0]['variance_class']} + {legs[1]['variance_class']}")
print(f"  ✅ VALID: {result['valid']}")
print(f"  Reasons: {result.get('reasons', [])}")
print(f"  Warnings: {result.get('warnings', [])}")

# Test 2: 2-leg parlay, same game (should fail with 2 same-game legs)
print("\n2. TWO-LEG PARLAY - SAME GAME (DIFFERENT POSITIONS)")
print("-" * 80)
play1, play2 = sample_plays[0], sample_plays[1]
legs = [
    {
        'prop_type': play1['prop_type'],
        'game_id': play1['matchup'],
        'player_id': play1['player'],
        'confidence': play1['confidence'],
        'variance_class': safeguards.determine_variance_class(play1['prop_type'])
    },
    {
        'prop_type': play2['prop_type'],
        'game_id': play2['matchup'],
        'player_id': play2['player'],
        'confidence': play2['confidence'],
        'variance_class': safeguards.determine_variance_class(play2['prop_type'])
    }
]
result = safeguards.validate_parlay(legs)
print(f"  Players: {play1['player']} (WR) + {play2['player']} (QB)")
print(f"  Props: {play1['prop_type']} + {play2['prop_type']}")
print(f"  Games: {play1['matchup']} + {play2['matchup']}")
print(f"  Variance: {legs[0]['variance_class']} + {legs[1]['variance_class']}")
print(f"  ✅ VALID: {result['valid']}")
print(f"  Reasons: {result.get('reasons', [])}")
print(f"  Warnings: {result.get('warnings', [])}")

# Test 3: 2-leg high variance parlay (should fail)
print("\n3. TWO-LEG PARLAY - TWO HIGH-VARIANCE PROPS")
print("-" * 80)
high_var_plays = [
    {
        'player': 'Xavier Worthy',
        'prop_type': 'Rush+Rec TDs OVER',
        'matchup': 'KC vs NO',
        'confidence': 88,
        'variance_class': 'HIGH_VAR'
    },
    {
        'player': 'Travis Etienne',
        'prop_type': 'Rush+Rec TDs OVER',
        'matchup': 'JAX vs IND',
        'confidence': 86,
        'variance_class': 'HIGH_VAR'
    }
]
legs = [
    {
        'prop_type': high_var_plays[0]['prop_type'],
        'game_id': high_var_plays[0]['matchup'],
        'player_id': high_var_plays[0]['player'],
        'confidence': high_var_plays[0]['confidence'],
        'variance_class': high_var_plays[0]['variance_class']
    },
    {
        'prop_type': high_var_plays[1]['prop_type'],
        'game_id': high_var_plays[1]['matchup'],
        'player_id': high_var_plays[1]['player'],
        'confidence': high_var_plays[1]['confidence'],
        'variance_class': high_var_plays[1]['variance_class']
    }
]
result = safeguards.validate_parlay(legs)
print(f"  Players: {high_var_plays[0]['player']} + {high_var_plays[1]['player']}")
print(f"  Props: {high_var_plays[0]['prop_type']} + {high_var_plays[1]['prop_type']}")
print(f"  Variance: {legs[0]['variance_class']} + {legs[1]['variance_class']}")
print(f"  ✅ VALID: {result['valid']}")
print(f"  Reasons: {result.get('reasons', [])}")

print("\n" + "=" * 80)
print("🏁 ANALYSIS COMPLETE")
