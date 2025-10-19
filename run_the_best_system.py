#!/usr/bin/env python3
"""
THE BEST INTEGRATED SYSTEM - October 16, 2025
Combines optimized_6_parlay_system.py with THE BEST V2 enforcement
Only generates parlays that meet THE BEST standards
"""

import sys
import subprocess
import json
import os
from datetime import datetime
from collections import Counter
from typing import Any, Dict, List, Optional
import pandas as pd  # TASK 3: For adaptive thresholds

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(ROOT_DIR, "deployment_results")


def refresh_data_feed() -> None:
    """Refresh data/nfl_props.csv by calling automate_data_ingestion.py."""

    script_path = os.path.join(ROOT_DIR, 'automate_data_ingestion.py')
    if not os.path.exists(script_path):
        print("⚠️  Data refresh skipped: automate_data_ingestion.py not found")
        return

    try:
        result = subprocess.run(
            ['python3', 'automate_data_ingestion.py'],
            capture_output=True,
            text=True,
            cwd=ROOT_DIR,
            check=False,
        )
    except OSError as exc:
        print(f"❌ Data refresh failed to start: {exc}")
        return

    stdout = result.stdout.strip()
    stderr = result.stderr.strip()

    if result.returncode != 0:
        print("❌ Data refresh failed")
        if stdout:
            print(stdout)
        if stderr:
            print(stderr)
    else:
        if stdout:
            print(stdout)
        if stderr:
            print(stderr)

def enforce_global_zero_overlap(parlays: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Ensure each player appears in at most one parlay across the slate."""

    filtered_parlays: List[Dict[str, Any]] = []
    all_players_used: set[str] = set()

    for parlay in parlays:
        parlay_players: set[str] = set()
        valid = True

        for leg in parlay.get('legs', []):
            player = str(leg.get('player', '')).strip()
            if not player:
                continue

            if player in all_players_used:
                print(f"   ⚠️ REJECTED: {parlay.get('name', 'PARLAY')} - Player '{player}' already used in another parlay")
                valid = False
                break

            if player in parlay_players:
                print(f"   ⚠️ REJECTED: {parlay.get('name', 'PARLAY')} - Player '{player}' appears twice in same parlay")
                valid = False
                break

            parlay_players.add(player)

        if valid:
            filtered_parlays.append(parlay)
            all_players_used.update(parlay_players)

    return filtered_parlays

def run_main_system() -> Optional[Dict[str, Any]]:
    """Run the main parlay system and return the parsed JSON output."""
    print("🏈 Running main 6-parlay system...")
    print("=" * 60)
    
    result = subprocess.run(
        ['python3', 'GitHub/optimized_6_parlay_system.py'],
        capture_output=True,
        text=True,
        cwd=ROOT_DIR
    )
    
    if result.returncode != 0:
        print(f"❌ System error: {result.stderr}")
        return None
    
    # Find the most recent JSON file
    if not os.path.isdir(RESULTS_DIR):
        print(f"❌ Results directory missing: {RESULTS_DIR}")
        return None

    json_files = [f for f in os.listdir(RESULTS_DIR) if f.startswith('parlay_locks_') and f.endswith('.json')]
    
    if not json_files:
        print("❌ No parlay JSON files found")
        return None
    
    # Get most recent
    latest_file = max(json_files)
    filepath = os.path.join(RESULTS_DIR, latest_file)
    
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    return data

def convert_to_the_best_format(parlay_data: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Convert system output to THE BEST V2 format."""

    if not parlay_data or 'parlays' not in parlay_data:
        return []

    converted: List[Dict[str, Any]] = []
    for parlay in parlay_data['parlays']:
        legs: List[Dict[str, Any]] = []
        for play in parlay.get('plays', []):
            conf = play.get('adjusted_confidence', play.get('confidence', 0))
            leg: Dict[str, Any] = {
                'player': play.get('player', ''),
                'market': play.get('market', ''),
                'confidence': conf,
                'line': play.get('line', 0),
                'prediction': play.get('prediction', '')
            }
            legs.append(leg)

        converted.append({
            'name': parlay.get('parlay_name', parlay.get('name', '')),
            'legs': legs,
            'stake': parlay.get('stake', 0)
        })

    return converted

def main():
    """Main execution"""
    print("\n" + "=" * 70)
    print("🎯 THE BEST INTEGRATED SYSTEM - OCTOBER 16, 2025")
    print("=" * 70)
    print("\nPhase 0: Refresh data feed")
    print("Phase 1: Generate parlays from main system")
    print("Phase 2: Enforce THE BEST V2 standards")
    print("Phase 3: Output only approved parlays\n")
    print("=" * 70)
    
    print("\n📡 PHASE 0: Refreshing data feed...")
    refresh_data_feed()

    # Step 1: Run main system
    print("\n📊 PHASE 1: Running main system...")
    parlay_data = run_main_system()
    
    if not parlay_data:
        print("❌ Failed to generate parlays")
        return
    
    print(f"✅ Generated {len(parlay_data.get('parlays', []))} preliminary parlays")
    
    # Step 2: Convert to THE BEST format
    print("\n📊 PHASE 2: Converting to THE BEST format...")
    converted_parlays = convert_to_the_best_format(parlay_data)
    print(f"✅ Converted {len(converted_parlays)} parlays")
    
    # Step 3: ENFORCE ZERO-OVERLAP BEFORE APPROVAL
    print("\n📊 PHASE 3A: Enforcing ZERO-OVERLAP constraint...")
    zero_overlap_parlays = enforce_global_zero_overlap(converted_parlays)
    print(f"✅ Checked zero-overlap: {len(converted_parlays)} → {len(zero_overlap_parlays)} parlays")
    
    # Step 3B: Enforce THE BEST standards (with TASK 3: Adaptive Thresholds)
    print("\n📊 PHASE 3B: Enforcing THE BEST V2 standards...")
    from the_best_v2_enforcer import TheBestV2
    
    # Load prop pool for adaptive threshold analysis
    prop_pool_df = None
    try:
        prop_pool_df = pd.read_csv('data/nfl_props.csv')
    except Exception as e:
        print(f"⚠️  Could not load prop pool for adaptive thresholds: {e}")
    
    the_best = TheBestV2(
        min_individual_confidence=55.0,  # Baseline (overridden if adaptive enabled)
        min_combined_probability=10.0,   # Baseline (overridden if adaptive enabled)
        max_daily_parlays=3,
        use_adaptive_thresholds=True,    # TASK 3: Enable adaptive thresholds
        prop_pool_df=prop_pool_df        # TASK 3: Pass prop pool for analysis
    )
    
    approved_parlays = the_best.enforce_the_best_standards(zero_overlap_parlays)
    
    # Step 3C: TASK 4 - Build FLEX parlays (moderate-risk tier)
    print("\n📊 PHASE 3C: Building FLEX parlays (moderate-risk tier)...")
    flex_parlays = []
    try:
        from moderate_risk_tier import ModerateRiskTier
        
        # Get used keys from approved high-confidence parlays
        used_keys = set()
        for parlay in approved_parlays:
            for leg in parlay.get('legs', []):
                key = f"{leg.get('player', '')}|{leg.get('market', '')}"
                used_keys.add(key)
        
        # Initialize FLEX system
        flex_system = ModerateRiskTier(
            min_confidence=55.0,
            max_confidence=62.0,  # Below median = moderate risk
            min_legs=3,
            max_legs=6,
            base_stake=1.0,
            max_stake=2.0
        )
        
        # Build FLEX parlays
        if prop_pool_df is not None:
            flex_parlays, final_used_keys = flex_system.build_flex_parlays(
                prop_pool_df,
                used_keys,
                max_parlays=3
            )
            print(f"✅ Generated {len(flex_parlays)} FLEX parlays")
        else:
            print("⚠️  Skipping FLEX parlays - no prop pool available")
            
    except Exception as e:
        print(f"⚠️  FLEX parlay generation failed: {e}")
    
    # Combine approved + FLEX parlays
    all_approved_parlays = approved_parlays + flex_parlays
    
    # Step 4: Generate final report
    report = the_best.generate_reality_check_report(converted_parlays, approved_parlays)
    print(report)
    
    # Step 5: Check if we're THE BEST today
    the_best.am_i_the_best_today(approved_parlays)
    
    # Step 6: Save ALL approved parlays (high-confidence + FLEX)
    if all_approved_parlays:
        output_file = f"deployment_results/THE_BEST_approved_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w') as f:
            json.dump({
                'date': datetime.now().isoformat(),
                'high_confidence_count': len(approved_parlays),
                'flex_count': len(flex_parlays),
                'total_approved': len(all_approved_parlays),
                'rejected_count': len(converted_parlays) - len(approved_parlays),
                'total_stake': sum(p.get('stake', 0) for p in all_approved_parlays),
                'parlays': all_approved_parlays
            }, f, indent=2)
        
        print(f"\n✅ All parlays saved to: {output_file}")
        
        # Print betting instructions - HIGH-CONFIDENCE FIRST
        print("\n" + "=" * 70)
        print("🎯 YOUR APPROVED BETTING SHEET - OCTOBER 17, 2025")
        print("=" * 70)
        
        if approved_parlays:
            print("\n🔥 HIGH-CONFIDENCE PARLAYS (60%+ confidence)")
            print("-" * 70)
            total_stake = 0
            for idx, parlay in enumerate(approved_parlays, 1):
                print(f"\n🔒 PARLAY {idx}: {parlay['name']}")
                print(f"   Stake: ${parlay['stake']:.2f} | Combined: {parlay.get('combined_probability', 0):.1f}%")
                print(f"   Legs:")
                for leg_idx, leg in enumerate(parlay['legs'], 1):
                    pred = leg.get('prediction', 'O')
                    line = leg.get('line', 0)
                    print(f"      {leg_idx}. {leg['player']} - {leg['market']} {pred}{line} ({leg['confidence']:.1f}%)")
                total_stake += parlay['stake']
            print(f"\n💰 HIGH-CONFIDENCE TOTAL: ${total_stake:.2f}")
        
        # Print FLEX parlays
        if flex_parlays:
            print("\n" + "-" * 70)
            print("💪 FLEX PARLAYS (Moderate-Risk Tier: 55-62% confidence)")
            print("-" * 70)
            flex_stake = 0
            for idx, parlay in enumerate(flex_parlays, 1):
                print(f"\n🔒 FLEX {idx}: {parlay['name']}")
                print(f"   Stake: ${parlay['stake']:.2f} | Combined: {parlay.get('combined_probability', 0):.1f}% | Legs: {parlay['num_legs']}")
                for leg_idx, leg in enumerate(parlay['legs'], 1):
                    pred = leg.get('prediction', 'O')
                    line = leg.get('line', 0)
                    player = leg['player'][:20]
                    market = leg['market'][:20]
                    print(f"      {leg_idx}. {player} - {market} {pred}{line} ({leg['confidence']:.1f}%)")
                flex_stake += parlay['stake']
            print(f"\n💰 FLEX TOTAL: ${flex_stake:.2f}")
        
        # Grand total
        grand_total = sum(p.get('stake', 0) for p in all_approved_parlays)
        print("\n" + "=" * 70)
        print(f"💰 GRAND TOTAL INVESTMENT: ${grand_total:.2f}")
        print(f"   ({len(approved_parlays)} high-confidence + {len(flex_parlays)} FLEX = {len(all_approved_parlays)} total)")
        print("=" * 70)
    else:
        print("\n🚨 ZERO PARLAYS APPROVED FOR TODAY")
        print("   THE BEST don't bet when standards aren't met")
        print("   THIS IS DISCIPLINE - NOT WEAKNESS")
        print("   Your bankroll thanks you for waiting")
    
    print("\n✅ THE BEST INTEGRATED SYSTEM COMPLETE")

if __name__ == "__main__":
    main()
