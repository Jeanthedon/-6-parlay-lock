#!/usr/bin/env python3
"""
Quick Test Script for NFL 2025 Intelligence System
Run this to verify your enhanced betting system is working
"""

import sys
import os
from datetime import datetime

def test_basic_system():
    """Test the original system"""
    print("🔥 TESTING ORIGINAL SYSTEM")
    print("-" * 40)
    
    try:
        from live_betting_system import LiveBettingSystem
        system = LiveBettingSystem()
        
        # Quick test - collect a few props
        props = system.collector.get_live_props('NFL')
        if props:
            print(f"✅ Original system working - collected {len(props)} props")
            return True
        else:
            print("⚠️ No props collected (API might be down)")
            return False
            
    except Exception as e:
        print(f"❌ Original system error: {e}")
        return False

def test_enhanced_system():
    """Test the enhanced system"""
    print("\n🧠 TESTING ENHANCED SYSTEM")
    print("-" * 40)
    
    try:
        from enhanced_nfl_betting_system import EnhancedNFLBettingSystem
        
        system = EnhancedNFLBettingSystem()
        print(f"✅ Enhanced system initialized for Week {system.current_week}")
        
        # Check intelligence layers
        if hasattr(system, 'sensor') and system.sensor:
            print("✅ Amazon Sensor Intelligence: LOADED")
        else:
            print("⚠️ Amazon Sensor Intelligence: NOT LOADED")
            
        if hasattr(system, 'rules') and system.rules:
            print("✅ Rule Change Engine: LOADED")
        else:
            print("⚠️ Rule Change Engine: NOT LOADED")
            
        if hasattr(system, 'narrative') and system.narrative:
            print("✅ Narrative Calendar: LOADED")
        else:
            print("⚠️ Narrative Calendar: NOT LOADED")
            
        if hasattr(system, 'incentives') and system.incentives:
            print("✅ Player Incentive Tracker: LOADED")
        else:
            print("⚠️ Player Incentive Tracker: NOT LOADED")
        
        return True
        
    except Exception as e:
        print(f"❌ Enhanced system error: {e}")
        return False

def run_intelligence_test():
    """Run the intelligence integration test"""
    print("\n🎯 RUNNING INTELLIGENCE INTEGRATION TEST")
    print("-" * 50)
    
    try:
        from nfl_intelligence_test import test_intelligence_modules
        result = test_intelligence_modules()
        
        if result:
            print("✅ Intelligence integration test: PASSED")
        else:
            print("❌ Intelligence integration test: FAILED")
            
        return result
        
    except Exception as e:
        print(f"❌ Intelligence test error: {e}")
        return False

def main():
    """Run all system tests"""
    print("🏈 NFL 2025 INTELLIGENCE SYSTEM - QUICK TEST")
    print("=" * 60)
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    results = {
        "basic_system": False,
        "enhanced_system": False,
        "intelligence_test": False
    }
    
    # Test original system
    results["basic_system"] = test_basic_system()
    
    # Test enhanced system
    results["enhanced_system"] = test_enhanced_system()
    
    # Test intelligence integration
    results["intelligence_test"] = run_intelligence_test()
    
    # Final summary
    print("\n📊 FINAL RESULTS")
    print("=" * 30)
    
    passed_tests = sum(results.values())
    total_tests = len(results)
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    success_rate = (passed_tests / total_tests) * 100
    print(f"\nOverall Success Rate: {success_rate:.0f}% ({passed_tests}/{total_tests})")
    
    if success_rate >= 66:  # At least 2/3 tests passed
        print("\n🚀 SYSTEM STATUS: READY FOR NFL BETTING!")
        print("\n💡 Next steps:")
        print("1. Run: python enhanced_nfl_betting_system.py")
        print("2. Compare with: python live_betting_system.py") 
        print("3. See the intelligence difference!")
    else:
        print("\n🔧 SYSTEM STATUS: NEEDS ATTENTION")
        print("\n💡 Troubleshooting:")
        print("1. Check that all files are present")
        print("2. Verify internet connection for live data")
        print("3. Check core/ directory structure")
    
    return results

if __name__ == "__main__":
    main()