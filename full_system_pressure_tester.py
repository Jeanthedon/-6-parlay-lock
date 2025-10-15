#!/usr/bin/env python3
"""
FULL SYSTEM PRESSURE TESTER v1.0
Simulates a full system run with injected chaos to validate architecture integrity
"""

import random
import pandas as pd
from datetime import datetime
from collections import defaultdict

# Simulate noisy prop intake
def mock_prop_intake():
    props = [
        {"player": "Tyreek Hill", "line": 89.5, "prop": "receiving_yds"},
        {"player": "Pat Mahome", "line": 278.5, "prop": "passing_yds"},  # intentional typo
        {"player": "Christian McCaffrey", "line": 0, "prop": "rush_tds"},  # edge line
        {"player": "Davante Adams", "line": 6.5, "prop": "receptions"},
        {"player": "Josh Allen", "line": None, "prop": "passing_yds"},  # missing line
        {"player": "Justin Jefferson", "line": 87.5, "prop": "receiving_yds"},
    ]
    print("✔️ Props pulled with chaos injected.")
    return props

# Simulate model predictions with randomness
def run_mock_model(props):
    results = []
    for prop in props:
        confidence = round(random.uniform(55, 95), 2)
        prediction = random.choice(["over", "under"])
        results.append({
            "player": prop["player"],
            "prop": prop["prop"],
            "line": prop["line"],
            "model_pick": prediction,
            "confidence": confidence
        })
    print("📊 Predictions generated with variance.")
    return results

# Confidence override system logic
def confidence_override(picks):
    final = []
    for pick in picks:
        instinct_override = random.choice(["keep", "flip"])
        final_pick = pick["model_pick"] if instinct_override == "keep" else ("under" if pick["model_pick"] == "over" else "over")
        pick["final_pick"] = final_pick
        pick["override"] = instinct_override
        final.append(pick)
    print("🧠 Confidence override layer applied.")
    return final

# Parlay builder with random logic and constraints
def build_mock_parlays(picks):
    random.shuffle(picks)
    pix6 = picks[:6]
    legs3 = [picks[i:i+3] for i in range(0, len(picks), 3) if len(picks[i:i+3]) == 3]
    print(f"🧱 Built {len(legs3)} 3-leg parlays and 1 Pix6.")
    return pix6, legs3

# Simulate game outcomes
def simulate_game_results(picks):
    for pick in picks:
        outcome = random.choice(["hit", "miss"])
        pick["result"] = outcome
    print("🎯 Fake results injected.")
    return picks

# Recap logic and bankroll tracking
def recap_day(picks):
    bankroll = 100
    win_count = 0
    for pick in picks:
        if pick["result"] == "hit":
            bankroll += 10
            win_count += 1
        else:
            bankroll -= 10
    print(f"💰 Recap complete. Wins: {win_count}/{len(picks)} | New Bankroll: ${bankroll}")
    df = pd.DataFrame(picks)
    df.to_csv(f"pressure_test_log_{datetime.now().strftime('%Y%m%d')}.csv", index=False)
    return bankroll

# Main execution
if __name__ == "__main__":
    props = mock_prop_intake()
    model_output = run_mock_model(props)
    overridden = confidence_override(model_output)
    pix6, parlay3 = build_mock_parlays(overridden)
    all_picks = simulate_game_results(pix6 + [item for sublist in parlay3 for item in sublist])
    final_bankroll = recap_day(all_picks)
