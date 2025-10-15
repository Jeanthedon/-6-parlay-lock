#!/usr/bin/env python3
"""
PARLAY SAFEGUARDS VERIFICATION PROTOCOL
Tests all safeguard rules to ensure proper implementation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from strategy.parlay_safeguards import ParlaySafeguards, VarianceClass

def verify_parlay_safeguards():
    """Verify parlay construction safeguards are functioning correctly"""
    print("\n🔍 PARLAY SAFEGUARDS VERIFICATION")
    print("="*80)
    
    # Initialize safeguards (without Venice for testing)
    safeguards = ParlaySafeguards()
    
    passed_tests = 0
    total_tests = 0
    
    # Test case 1: Invalid same-game legs
    print("\n1. SAME-GAME LEGS TEST")
    print("-" * 80)
    total_tests += 1
    invalid_parlay = [
        {"prop_type": "PASSING_YARDS OVER", "game_id": "game1", "confidence": 85.0},
        {"prop_type": "RUSHING_YARDS OVER", "game_id": "game1", "confidence": 82.0},
        {"prop_type": "RUSHING_YARDS OVER", "game_id": "game1", "confidence": 80.0}
    ]
    result = safeguards.validate_parlay(invalid_parlay)
    test_pass = not result['valid']
    if test_pass:
        passed_tests += 1
    print(f"• Expected failure: {'✅ PASS' if test_pass else '❌ FAIL'}")
    print(f"• Reason: {result['reasons'][0] if result['reasons'] else 'None'}")
    
    # Test case 2: Valid parlay
    print("\n2. VALID PARLAY TEST")
    print("-" * 80)
    total_tests += 1
    valid_parlay = [
        {"prop_type": "PASSING_YARDS OVER", "game_id": "game1", "confidence": 85.0, "variance_class": "MID_VAR"},
        {"prop_type": "RECEIVING_YARDS OVER", "game_id": "game2", "confidence": 82.0, "variance_class": "MID_VAR"},
        {"prop_type": "RUNS OVER", "game_id": "game3", "confidence": 78.0, "variance_class": "MID_VAR"}
    ]
    result = safeguards.validate_parlay(valid_parlay)
    test_pass = result['valid']
    if test_pass:
        passed_tests += 1
    print(f"• Expected success: {'✅ PASS' if test_pass else '❌ FAIL'}")
    print(f"• Warnings: {len(result['warnings'])}")
    
    # Test case 3: High variance restriction
    print("\n3. HIGH VARIANCE TEST")
    print("-" * 80)
    total_tests += 1
    high_var_parlay = [
        {"prop_type": "PASSING_TOUCHDOWNS OVER", "game_id": "game1", "confidence": 85.0, "variance_class": "HIGH_VAR"},
        {"prop_type": "RUSHING_TOUCHDOWNS OVER", "game_id": "game2", "confidence": 82.0, "variance_class": "HIGH_VAR"}
    ]
    result = safeguards.validate_parlay(high_var_parlay)
    test_pass = not result['valid']
    if test_pass:
        passed_tests += 1
    print(f"• Expected failure: {'✅ PASS' if test_pass else '❌ FAIL'}")
    print(f"• Reason: {result['reasons'][0] if result['reasons'] else 'None'}")
    
    # Test case 4: Negative correlation
    print("\n4. NEGATIVE CORRELATION TEST")
    print("-" * 80)
    total_tests += 1
    neg_corr_parlay = [
        {"prop_type": "PASSING_YARDS OVER", "game_id": "game1", "confidence": 85.0, "player_id": "QB1"},
        {"prop_type": "RUSHING_YARDS OVER", "game_id": "game1", "confidence": 82.0, "player_id": "RB1"}
    ]
    result = safeguards.validate_parlay(neg_corr_parlay)
    test_pass = not result['valid']
    if test_pass:
        passed_tests += 1
    print(f"• Expected failure: {'✅ PASS' if test_pass else '❌ FAIL'}")
    print(f"• Reason: {result['reasons'][0] if result['reasons'] else 'None'}")
    
    # Test case 5: Confidence differential warning
    print("\n5. CONFIDENCE DIFFERENTIAL TEST")
    print("-" * 80)
    total_tests += 1
    wide_conf_parlay = [
        {"prop_type": "PASSING_YARDS OVER", "game_id": "game1", "confidence": 90.0, "variance_class": "MID_VAR"},
        {"prop_type": "RECEIVING_YARDS OVER", "game_id": "game2", "confidence": 60.0, "variance_class": "MID_VAR"}
    ]
    result = safeguards.validate_parlay(wide_conf_parlay)
    has_warning = any('confidence range' in str(w).lower() for w in result['warnings'])
    test_pass = has_warning
    if test_pass:
        passed_tests += 1
    print(f"• Expected warning: {'✅ PASS' if test_pass else '❌ FAIL'}")
    print(f"• Warnings: {result['warnings']}")
    print(f"• Confidence range: {90.0 - 60.0} (threshold: {safeguards.CONFIDENCE_DIFF_THRESHOLD})")
    
    # Test case 6: Variance class determination
    print("\n6. VARIANCE CLASS DETERMINATION TEST")
    print("-" * 80)
    total_tests += 1
    test_props = {
        "Pass Completions": VarianceClass.LOW_VAR.value,
        "Rushing Yards": VarianceClass.MID_VAR.value,
        "Rush+Rec TDs": VarianceClass.HIGH_VAR.value,
        "First TD": VarianceClass.ULTRA_VAR.value
    }
    
    all_correct = True
    for prop, expected in test_props.items():
        result = safeguards.determine_variance_class(prop)
        if result != expected:
            all_correct = False
            print(f"  ❌ {prop}: Expected {expected}, got {result}")
        else:
            print(f"  ✅ {prop}: {result}")
    
    if all_correct:
        passed_tests += 1
    
    # Final results
    print("\n" + "="*80)
    print(f"🏁 VERIFICATION COMPLETE: {passed_tests}/{total_tests} TESTS PASSED")
    print("="*80)
    
    if passed_tests == total_tests:
        print("✅ ALL SAFEGUARDS FUNCTIONING CORRECTLY")
        print("🚀 Ready for production use")
    else:
        print(f"⚠️  {total_tests - passed_tests} test(s) failed")
        print("🔧 Review implementation before production use")
    
    return passed_tests == total_tests


if __name__ == "__main__":
    success = verify_parlay_safeguards()
    sys.exit(0 if success else 1)
