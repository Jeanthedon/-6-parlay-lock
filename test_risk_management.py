#!/usr/bin/env python3
"""
Quick test to verify risk management integration
Run this to ensure all components are working
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_bankroll_manager():
    """Test BankrollManager class"""
    print("🧪 Testing BankrollManager...")
    
    from optimized_6_parlay_system import BankrollManager
    
    # Create instance
    manager = BankrollManager(default_bankroll=1000.0)
    
    # Check methods exist
    assert hasattr(manager, 'get_bankroll'), "Missing get_bankroll method"
    assert hasattr(manager, 'check_stop_loss'), "Missing check_stop_loss method"
    assert hasattr(manager, 'get_risk_limits'), "Missing get_risk_limits method"
    assert hasattr(manager, 'update_bankroll'), "Missing update_bankroll method"
    
    # Test get_bankroll
    bankroll = manager.get_bankroll()
    assert isinstance(bankroll, (int, float)), "Bankroll should be numeric"
    print(f"  ✅ Bankroll: ${bankroll:,.2f}")
    
    # Test check_stop_loss
    stop_loss = manager.check_stop_loss()
    assert isinstance(stop_loss, dict), "Stop-loss should return dict"
    assert 'daily' in stop_loss, "Missing daily stop-loss"
    assert 'weekly' in stop_loss, "Missing weekly stop-loss"
    assert 'consecutive_losses' in stop_loss, "Missing consecutive stop-loss"
    print(f"  ✅ Stop-loss checks: {len([k for k, v in stop_loss.items() if v])} triggered")
    
    # Test get_risk_limits
    limits = manager.get_risk_limits()
    assert isinstance(limits, dict), "Risk limits should return dict"
    assert 'daily_max' in limits, "Missing daily_max limit"
    assert 'prop_max' in limits, "Missing prop_max limit"
    print(f"  ✅ Daily max: ${limits['daily_max']:,.2f}, Prop max: ${limits['prop_max']:,.2f}")
    
    print("✅ BankrollManager: PASSED\n")

def test_risk_analyzer():
    """Test RiskAnalyzer class"""
    print("🧪 Testing RiskAnalyzer...")
    
    from optimized_6_parlay_system import RiskAnalyzer
    
    # Create instance
    analyzer = RiskAnalyzer()
    
    # Check methods exist
    assert hasattr(analyzer, 'calculate_hhi'), "Missing calculate_hhi method"
    assert hasattr(analyzer, 'interpret_hhi'), "Missing interpret_hhi method"
    assert hasattr(analyzer, 'detect_correlations'), "Missing detect_correlations method"
    assert hasattr(analyzer, 'apply_correlation_adjustments'), "Missing apply_correlation_adjustments method"
    
    # Test HHI calculation
    stakes = [100, 80, 60, 40, 20]
    hhi = analyzer.calculate_hhi(stakes)
    assert isinstance(hhi, int), "HHI should be integer"
    interpretation = analyzer.interpret_hhi(hhi)
    print(f"  ✅ HHI: {hhi} ({interpretation})")
    
    # Test correlation detection
    props = [
        {"player": "Player A", "game_id": "GAME1", "team": "TEAM1"},
        {"player": "Player A", "game_id": "GAME1", "team": "TEAM1"},  # Same player
        {"player": "Player B", "game_id": "GAME1", "team": "TEAM1"},  # Same game
        {"player": "Player C", "game_id": "GAME2", "team": "TEAM1"},  # Same team
    ]
    correlations = analyzer.detect_correlations(props)
    assert isinstance(correlations, dict), "Correlations should return dict"
    print(f"  ✅ Detected: {len(correlations['same_player'])} same player, {len(correlations['same_game'])} same game, {len(correlations['same_team'])} same team")
    
    # Test correlation adjustments
    stakes_list = [100.0, 100.0, 100.0, 100.0]
    adjusted = analyzer.apply_correlation_adjustments(props, stakes_list)
    assert isinstance(adjusted, list), "Adjusted stakes should be list"
    assert len(adjusted) == len(stakes_list), "Adjusted stakes should match input length"
    print(f"  ✅ Adjusted stakes: {[f'${s:.2f}' for s in adjusted]}")
    
    print("✅ RiskAnalyzer: PASSED\n")

def test_system_integration():
    """Test OptimizedSixParlaySystem with risk management"""
    print("🧪 Testing System Integration...")
    
    from optimized_6_parlay_system import OptimizedSixParlaySystem
    
    # Test with advanced risk enabled
    system = OptimizedSixParlaySystem(total_bankroll=1000.0, use_advanced_risk=True)
    assert system.use_advanced_risk, "Advanced risk should be enabled"
    assert system.bankroll_manager is not None, "BankrollManager should be initialized"
    assert system.risk_analyzer is not None, "RiskAnalyzer should be initialized"
    print("  ✅ System created with advanced risk management")
    
    # Test Kelly sizing
    stake = system.kelly_stake_sizing(parlay_confidence=75.0, tier=1, parlay_odds=3.0)
    assert isinstance(stake, (int, float)), "Kelly stake should be numeric"
    assert stake > 0, "Kelly stake should be positive"
    print(f"  ✅ Kelly sizing: ${stake:.2f} for 75% confidence")
    
    # Test with advanced risk disabled
    system_basic = OptimizedSixParlaySystem(total_bankroll=1000.0, use_advanced_risk=False)
    assert not system_basic.use_advanced_risk, "Advanced risk should be disabled"
    assert system_basic.bankroll_manager is None, "BankrollManager should be None"
    assert system_basic.risk_analyzer is None, "RiskAnalyzer should be None"
    print("  ✅ System works without advanced risk management (backwards compatible)")
    
    print("✅ System Integration: PASSED\n")

def test_kelly_formula():
    """Test Kelly Criterion formula"""
    print("🧪 Testing Kelly Formula...")
    
    from optimized_6_parlay_system import OptimizedSixParlaySystem
    
    system = OptimizedSixParlaySystem(total_bankroll=10000.0, use_advanced_risk=True)
    system.use_kelly_sizing = True
    
    # Test various confidence levels
    test_cases = [
        (60.0, 2.0, "Low confidence, low odds"),
        (75.0, 3.0, "Medium confidence, medium odds"),
        (85.0, 4.0, "High confidence, high odds"),
    ]
    
    for confidence, odds, description in test_cases:
        stake = system.kelly_stake_sizing(confidence, tier=1, parlay_odds=odds)
        pct_of_bankroll = (stake / system.total_bankroll) * 100
        print(f"  ✅ {description}: ${stake:,.2f} ({pct_of_bankroll:.2f}% of bankroll)")
        
        # Verify constraints
        assert stake >= 10.0, f"Stake too small: ${stake}"  # Min $10
        assert stake <= 1000.0, f"Stake too large: ${stake}"  # Max 10% of $10k
    
    print("✅ Kelly Formula: PASSED\n")

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("RISK MANAGEMENT INTEGRATION TEST SUITE")
    print("="*60 + "\n")
    
    try:
        test_bankroll_manager()
        test_risk_analyzer()
        test_system_integration()
        test_kelly_formula()
        
        print("="*60)
        print("✅ ALL TESTS PASSED")
        print("="*60)
        print("\n💡 Risk management is fully integrated and operational!")
        print("   Run: python3 optimized_6_parlay_system.py")
        
        return 0
    
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        return 1
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
