#!/usr/bin/env python3
"""
Test context multiplier integration
Demonstrates how weather/location affects confidence scores
"""

from confidence_override_engine import ConfidenceOverrideEngine

def test_context_adjustments():
    """Test various weather/location scenarios"""
    
    # Initialize engine
    engine = ConfidenceOverrideEngine(use_calibration=True)
    
    print("=" * 80)
    print("🧪 TESTING CONTEXT-AWARE CONFIDENCE ADJUSTMENTS")
    print("=" * 80)
    
    # Test scenarios
    scenarios = [
        # (base_conf, market, weather, location, description)
        (70.0, "Passing Yards", "dome", "home", "QB in dome at home"),
        (70.0, "Passing Yards", "rain", "away", "QB in rain away"),
        (70.0, "Receiving Yards", "clear", "away", "WR in clear weather away"),
        (70.0, "Receiving Yards", "rain", "home", "WR in rain at home"),
        (70.0, "Receiving Yards", "dome", "home", "WR in dome at home"),
        (70.0, "Receptions", "dome", "home", "Receptions in dome at home"),
        (70.0, "Rushing Yards", "clear", "home", "RB in clear at home"),
        (70.0, "Rushing Yards", "dome", "home", "RB in dome at home"),
    ]
    
    print(f"\n{'Scenario':<40} | {'Base':<5} → {'Adjusted':<8} | {'Notes':<40}")
    print("-" * 80)
    
    for base_conf, market, weather, location, desc in scenarios:
        adjusted_conf, notes = engine.apply_context_adjustment(
            base_conf, market, weather, location
        )
        
        delta = adjusted_conf - base_conf
        delta_str = f"{delta:+.1f}%"
        notes_str = "; ".join(notes) if notes else "No adjustment"
        
        print(f"{desc:<40} | {base_conf:<5.1f} → {adjusted_conf:<8.1f} | {delta_str}")
        if notes:
            for note in notes:
                print(f"  {note}")
    
    print("\n" + "=" * 80)
    print("✅ Context adjustment test complete!")
    print("=" * 80)

if __name__ == "__main__":
    test_context_adjustments()
