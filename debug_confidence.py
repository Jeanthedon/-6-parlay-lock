#!/usr/bin/env python3
"""Debug script to see confidence distribution after bias balancing"""

import pandas as pd
from bias_tracker import BiasTracker

# Load data
df = pd.read_csv('data/nfl_props.csv')
print(f"Original data: {len(df)} plays, all predictions:")
print(df['prediction'].value_counts())
print(f"\nOriginal confidence range: {df['confidence'].min()}-{df['confidence'].max()}")

# Apply bias tracker
tracker = BiasTracker()
is_balanced, bias_report = tracker.check_slate_bias(df, verbose=False)

if not is_balanced:
    print(f"\n🔄 Applying auto-balance...")
    df = tracker.auto_balance_predictions(df)
    
print(f"\nAfter bias balance: {len(df)} plays")
print(df['prediction'].value_counts())
print(f"\nConfidence range: {df['confidence'].min()}-{df['confidence'].max()}")

# Show top 20 by confidence
print(f"\n📊 Top 20 plays by confidence:")
print("="*80)
top_20 = df.nlargest(20, 'confidence')[['player', 'market', 'prediction', 'line', 'confidence']]
for idx, row in top_20.iterrows():
    pred = f"{row['prediction']}{row['line']}"
    print(f"{row['player']:25s} {row['market']:20s} {pred:8s} ({row['confidence']:.1f}%)")

# Count overs vs unders in top 50
top_50 = df.nlargest(50, 'confidence')
top_50_overs = (top_50['prediction'].str.upper() == 'OVER').sum()
top_50_unders = (top_50['prediction'].str.upper() == 'UNDER').sum()
print(f"\n📈 Top 50 by confidence: {top_50_overs} overs / {top_50_unders} unders")

# Show some UNDER examples if they exist
unders_df = df[df['prediction'].str.upper() == 'UNDER'].nlargest(10, 'confidence')
if len(unders_df) > 0:
    print(f"\n📉 Top 10 UNDER plays:")
    print("="*80)
    for idx, row in unders_df.iterrows():
        pred = f"{row['prediction']}{row['line']}"
        print(f"{row['player']:25s} {row['market']:20s} {pred:8s} ({row['confidence']:.1f}%)")
else:
    print(f"\n❌ NO UNDER PLAYS FOUND!")
