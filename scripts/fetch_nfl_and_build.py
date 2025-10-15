#!/usr/bin/env python3
"""
Fetch fresh NFL props (from CSV fallback or providers) and build EV-ranked parlays.
Does not overwrite deployment_results/real_names_betting_sheet.csv.
Saves outputs with nfl_* filenames.
"""

import os
import sys
import pandas as pd
from datetime import datetime

# Ensure project root is on sys.path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from live_data_providers import LivePropsAggregator
from optimized_6_parlay_system import OptimizedSixParlaySystem
from parlay_builder import Leg, build_parlays, print_parlays


def ensure_output_dir(path: str = "deployment_results"):
    os.makedirs(path, exist_ok=True)


def fetch_nfl_df() -> pd.DataFrame:
    agg = LivePropsAggregator()
    df = agg.fetch_all_props("NFL")
    # Fallback: ensure key columns exist
    required = ['player', 'market', 'line', 'confidence', 'team']
    for col in required:
        if col not in df.columns:
            df[col] = None
    return df


def build_leg(row: pd.Series, override_engine) -> Leg:
    # Get override tags/variance/trust
    player_data = {
        'name': row['player'],
        'team': row.get('team', ''),
        'game_id': row.get('game_id', ''),
        'stadium': row.get('stadium', '')
    }
    override = override_engine.evaluate(
        player=player_data,
        prop_type=row['market'],
        line=row['line'],
        model_projection=row.get('projection', row['line']),
        venice_confidence=row['confidence']
    )
    # Simple variance mapping for NFL props
    high_var = {'rec_tds', 'rush_tds', 'pass_tds'}
    low_var = {'receptions', 'rush_attempts'}
    if row['market'] in high_var:
        variance = 'high'
    elif row['market'] in low_var:
        variance = 'low'
    else:
        variance = 'medium'
    # Trust tagging via override engine trust list
    trust_tier = 'CERTIFIED' if override_engine._is_certified(row['player'], row['market']) else 'PROVEN'
    side = row.get('prediction', 'OVER').upper()
    return Leg(
        player=row['player'],
        team=row.get('team', ''),
        game_id=row.get('game_id', ''),
        prop_type=row['market'],
        side=side,
        line=float(row['line']),
        venice_conf=float(row['confidence']),
        model_projection=float(row.get('projection', row['line'])),
        edge=float(row.get('edge', 0.0)),
        book_diff=float(row.get('book_diff', 0.0)),
        override=override,
        variance=variance,
        trust_tier=trust_tier,
        flags=tuple(),
        stadium=row.get('stadium', ''),
        opponent=row.get('opponent', '')
    )


def main():
    ensure_output_dir()
    print("\n📡 Fetching fresh NFL props...")
    df = fetch_nfl_df()
    if df.empty:
        print("❌ No NFL props available.")
        return

    system = OptimizedSixParlaySystem()
    legs = []
    for _, row in df.iterrows():
        try:
            leg = build_leg(row, system.override_engine)
            if leg.override != 'RED':
                legs.append(leg)
        except Exception as e:
            print(f"⚠️  Skipping row due to error: {e}")
    print(f"✅ {len(legs)} legs after override filtering")

    parlays = build_parlays(legs, parlay_sizes=[3,4,5], max_parlays=10, mode='auto')

    # Save outputs
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    out_json = f"deployment_results/nfl_parlays_{ts}.json"
    out_txt = f"deployment_results/nfl_parlays_{ts}.txt"

    # Simple serialization for legs
    serializable = []
    for p in parlays:
        serializable.append({
            'size': p['size'],
            'type': p['type'],
            'ev': p['ev'],
            'avg_confidence': p['avg_confidence'],
            'legs': [leg.__dict__ for leg in p['legs']]
        })

    import json
    with open(out_json, 'w') as f:
        json.dump({'parlays': serializable, 'generated_at': datetime.now().isoformat()}, f, indent=2)
    with open(out_txt, 'w') as f:
        # pretty print
        from io import StringIO
        buf = StringIO()
        print_parlays(parlays, show_top_n=min(5, len(parlays)))
        # Since print_parlays prints to stdout, we won't capture here; write a simple summary
        for i, p in enumerate(parlays[:5], 1):
            f.write(f"PARLAY #{i} - {p['type']} {p['size']}-LEG | EV: ${p['ev']:.2f} | Avg: {p['avg_confidence']:.1f}%\n")
            for j, leg in enumerate(p['legs'], 1):
                f.write(f"  {j}. {leg.player} {leg.prop_type} {leg.side} {leg.line}\n")
            f.write("\n")

    print(f"\n💾 Saved NFL parlays to:\n - {out_json}\n - {out_txt}")


if __name__ == '__main__':
    main()
