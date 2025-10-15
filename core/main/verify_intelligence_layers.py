#!/usr/bin/env python3
"""
Venice Intelligence System Verification
Tests all intelligence layers and integration points
Confirms system readiness for NFL 2025 season betting
"""

import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any

# Add paths for imports
sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    from data.amazon_sensor_integrator import AmazonSensorIntegrator, PropInput
    from rule_changes.rule_change_engine import RuleChangeEngine
    from narrative.narrative_calendar import NarrativeCalendar
    from incentives.player_incentive_tracker import PlayerIncentiveTracker
    from main.venice_orchestrator import VeniceOrchestrator
    INTELLIGENCE_LAYERS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Intelligence layer import error: {e}")
    INTELLIGENCE_LAYERS_AVAILABLE = False

def verify_intelligence_layers():
    """Verify all intelligence layers are functioning correctly"""
    print("\n🔍 VENICE INTELLIGENCE LAYER VERIFICATION")
    print("="*60)
    
    # Determine current week (simplified for demo)
    current_week = 5  # Using Week 5 as example (London games week)
    print(f"\n📅 Testing NFL Week: {current_week}")
    
    verification_results = {
        "layers_tested": 0,
        "layers_passed": 0,
        "errors": [],
        "warnings": [],
        "system_ready": False
    }
    
    try:
        # 1. Test Amazon Sensor Integration
        print("\n1. 🔬 AMAZON SENSOR INTEGRATION TEST")
        verification_results["layers_tested"] += 1
        
        if test_sensor_integration(current_week):
            verification_results["layers_passed"] += 1
            print("  ✅ Sensor integration: PASSED")
        else:
            verification_results["errors"].append("Sensor integration failed")
            print("  ❌ Sensor integration: FAILED")
        
        # 2. Test Rule Change Engine
        print("\n2. ⚖️ RULE CHANGE ENGINE TEST")
        verification_results["layers_tested"] += 1
        
        if test_rule_change_engine(current_week):
            verification_results["layers_passed"] += 1
            print("  ✅ Rule change engine: PASSED")
        else:
            verification_results["errors"].append("Rule change engine failed")
            print("  ❌ Rule change engine: FAILED")
        
        # 3. Test Narrative Calendar
        print("\n3. 📰 NARRATIVE CALENDAR TEST")
        verification_results["layers_tested"] += 1
        
        if test_narrative_calendar(current_week):
            verification_results["layers_passed"] += 1
            print("  ✅ Narrative calendar: PASSED")
        else:
            verification_results["errors"].append("Narrative calendar failed")
            print("  ❌ Narrative calendar: FAILED")
        
        # 4. Test Incentive Tracker
        print("\n4. 💰 INCENTIVE TRACKER TEST")
        verification_results["layers_tested"] += 1
        
        if test_incentive_tracker(current_week):
            verification_results["layers_passed"] += 1
            print("  ✅ Incentive tracker: PASSED")
        else:
            verification_results["errors"].append("Incentive tracker failed")
            print("  ❌ Incentive tracker: FAILED")
        
        # 5. Test Full Integration
        print("\n5. 🎯 FULL SYSTEM INTEGRATION TEST")
        verification_results["layers_tested"] += 1
        
        if test_full_integration(current_week):
            verification_results["layers_passed"] += 1
            print("  ✅ Full integration: PASSED")
        else:
            verification_results["errors"].append("Full integration failed")
            print("  ❌ Full integration: FAILED")
        
    except Exception as e:
        verification_results["errors"].append(f"Verification error: {str(e)}")
        print(f"  ❌ Verification error: {e}")
    
    # Final assessment
    success_rate = (verification_results["layers_passed"] / verification_results["layers_tested"]) * 100
    verification_results["success_rate"] = success_rate
    
    if success_rate >= 80:
        verification_results["system_ready"] = True
        print(f"\n✅ SYSTEM VERIFICATION: PASSED ({success_rate:.0f}%)")
        print("🚀 VENICE INTELLIGENCE SYSTEM READY FOR NFL 2025 SEASON")
    else:
        print(f"\n❌ SYSTEM VERIFICATION: FAILED ({success_rate:.0f}%)")
        print("🔧 Please fix errors before deployment")
    
    # Display summary
    display_verification_summary(verification_results)
    
    return verification_results

def test_sensor_integration(week: int) -> bool:
    """Test Amazon sensor integration functionality"""
    try:
        integrator = AmazonSensorIntegrator()
        
        # Test prop creation
        test_prop = PropInput(
            player="Josh Allen", team="BUF", prop_type="passing_yards",
            line_pp=275.5, direction="over", mu=285.0,
            metadata={"position": "QB", "week": week}
        )
        
        # Test sensor impact calculation
        impact = integrator.get_player_impact_score("josh_allen", f"week_{week}", "QB")
        if not (0 <= impact <= 10):
            return False
        
        # Test value identification
        value_props = integrator.identify_value_opportunities([test_prop])
        
        print(f"    • Sensor impact score: {impact:.1f}/10")
        print(f"    • Value opportunities identified: {len(value_props)}")
        
        return True
        
    except Exception as e:
        print(f"    ❌ Sensor test error: {e}")
        return False

def test_rule_change_engine(week: int) -> bool:
    """Test rule change engine functionality"""
    try:
        engine = RuleChangeEngine()
        
        # Test rule impact summary
        impact_summary = engine.get_rule_impact_summary(week)
        if not impact_summary:
            return False
        
        # Test prop adjustment
        test_prop = PropInput(
            player="Team Total", team="KC", prop_type="kickoff_return_yards",
            line_pp=22.5, direction="over", mu=25.8,
            metadata={"game_context": "special_teams"}
        )
        
        adjusted = engine.adjust_projection(test_prop, week)
        rule_value_props = engine.identify_rule_value([test_prop], week)
        
        print(f"    • Active rule adjustments: {len(impact_summary)}")
        print(f"    • Rule value opportunities: {len(rule_value_props)}")
        print(f"    • Original projection: {test_prop.mu:.1f} → Adjusted: {adjusted.mu:.1f}")
        
        return True
        
    except Exception as e:
        print(f"    ❌ Rule engine test error: {e}")
        return False

def test_narrative_calendar(week: int) -> bool:
    """Test narrative calendar functionality"""
    try:
        calendar = NarrativeCalendar(week)
        
        # Test active narratives
        active_narratives = calendar.get_active_narratives("thursday", "BUF", "MIA")
        
        # Test narrative report
        report = calendar.get_weekly_narrative_report()
        
        # Test prop narrative analysis
        test_prop = PropInput(
            player="Lamar Jackson", team="BAL", prop_type="passing_yards",
            line_pp=275.5, direction="over", mu=265.0,
            metadata={
                "game_day": "sunday", "opponent": "TEN", "network": "cbs_london",
                "international_game": True
            }
        )
        
        adjustment = calendar.calculate_narrative_adjustment(test_prop)
        is_value = calendar.is_narrative_value(test_prop)
        
        print(f"    • Active narratives: {len(active_narratives)}")
        print(f"    • Narrative adjustment: {adjustment:+.2f}")
        print(f"    • Narrative value detected: {is_value}")
        
        return True
        
    except Exception as e:
        print(f"    ❌ Narrative test error: {e}")
        return False

def test_incentive_tracker(week: int) -> bool:
    """Test player incentive tracker functionality"""
    try:
        tracker = PlayerIncentiveTracker()
        
        # Test incentive impact calculation
        impact = tracker.get_incentive_impact("Mike Evans", "receiving_yards", week)
        
        # Test high impact players
        high_impact = tracker.get_high_impact_players(week)
        
        # Test Week 18 specials (if applicable)
        week_18_specials = tracker.get_week_18_specials()
        
        # Test prop adjustment
        test_prop = PropInput(
            player="Baker Mayfield", team="TB", prop_type="passing_yards",
            line_pp=275.5, direction="over", mu=268.0,
            metadata={"week": week}
        )
        
        adjusted_props = tracker.adjust_for_incentives([test_prop], week)
        
        print(f"    • Mike Evans incentive impact: {impact:.1%}")
        print(f"    • High impact players: {len(high_impact)}")
        print(f"    • Week 18 specials: {len(week_18_specials)}")
        print(f"    • Props with incentive boost: {sum(1 for p in adjusted_props if 'incentive_boost' in p.metadata)}")
        
        return True
        
    except Exception as e:
        print(f"    ❌ Incentive test error: {e}")
        return False

def test_full_integration(week: int) -> bool:
    """Test full system integration"""
    try:
        # Test Venice Orchestrator initialization
        orchestrator = VeniceOrchestrator(week)
        
        # Test week detection
        detected_week = orchestrator._detect_current_week()
        
        # Test pipeline components
        has_sensor = hasattr(orchestrator, 'sensor')
        has_rules = hasattr(orchestrator, 'rules')
        has_narrative = hasattr(orchestrator, 'narrative')
        has_incentives = hasattr(orchestrator, 'incentives')
        
        # Test PropInput conversion (with sample data)
        sample_props = [{
            'player': 'Josh Allen',
            'team': 'BUF',
            'prop_type': 'passing_yards',
            'line': 275.5,
            'league': 'NFL'
        }]
        
        prop_inputs = orchestrator._convert_to_prop_inputs(sample_props)
        
        print(f"    • Week detection: {detected_week}")
        print(f"    • Intelligence layers loaded: {sum([has_sensor, has_rules, has_narrative, has_incentives])}/4")
        print(f"    • PropInput conversion: {len(prop_inputs)} props converted")
        
        return all([has_sensor, has_rules, has_narrative, has_incentives]) and len(prop_inputs) > 0
        
    except Exception as e:
        print(f"    ❌ Integration test error: {e}")
        return False

def display_verification_summary(results: Dict[str, Any]) -> None:
    """Display comprehensive verification summary"""
    print(f"\n📊 VERIFICATION SUMMARY")
    print("="*40)
    print(f"• Layers Tested: {results['layers_tested']}")
    print(f"• Layers Passed: {results['layers_passed']}")
    print(f"• Success Rate: {results.get('success_rate', 0):.0f}%")
    print(f"• System Ready: {'✅ YES' if results['system_ready'] else '❌ NO'}")
    
    if results["errors"]:
        print(f"\n❌ ERRORS ({len(results['errors'])}):")
        for error in results["errors"]:
            print(f"  • {error}")
    
    if results["warnings"]:
        print(f"\n⚠️ WARNINGS ({len(results['warnings'])}):")
        for warning in results["warnings"]:
            print(f"  • {warning}")
    
    if results["system_ready"]:
        print(f"\n🎯 SYSTEM CAPABILITIES:")
        print(f"  • Amazon sensor data integration")
        print(f"  • 2025 NFL rule change adjustments")
        print(f"  • Narrative market inefficiency detection")
        print(f"  • Player incentive performance boosts")
        print(f"  • Multi-layer edge calculation")
        print(f"  • Confidence scoring")
        
        print(f"\n🚀 READY FOR NFL 2025 BETTING SEASON!")
        print(f"   Run 'python core/main/venice_orchestrator.py' to start")

def run_sample_analysis() -> None:
    """Run a sample analysis to demonstrate system capabilities"""
    print(f"\n🎲 SAMPLE ANALYSIS DEMONSTRATION")
    print("="*50)
    
    try:
        # Create sample orchestrator
        orchestrator = VeniceOrchestrator(5)  # Week 5
        
        # Create sample props
        sample_props = [
            {
                'player': 'Josh Allen',
                'team': 'BUF', 
                'prop_type': 'passing_yards',
                'line': 275.5,
                'league': 'NFL'
            },
            {
                'player': 'Derrick Henry',
                'team': 'BAL',
                'prop_type': 'rushing_yards', 
                'line': 85.5,
                'league': 'NFL'
            },
            {
                'player': 'Mike Evans',
                'team': 'TB',
                'prop_type': 'receiving_yards',
                'line': 82.5,
                'league': 'NFL'
            }
        ]
        
        # Convert to PropInputs
        prop_inputs = orchestrator._convert_to_prop_inputs(sample_props)
        
        # Apply intelligence layers
        print(f"\n🧠 Applying intelligence to {len(prop_inputs)} sample props...")
        
        # Sensor analysis
        sensor_enhanced = orchestrator._apply_sensor_intelligence(prop_inputs)
        
        # Rule analysis  
        rule_adjusted = orchestrator._apply_rule_changes(sensor_enhanced)
        
        # Narrative analysis
        narrative_analyzed = orchestrator._apply_narrative_analysis(rule_adjusted)
        
        # Incentive analysis
        incentive_adjusted = orchestrator._apply_incentive_tracking(narrative_analyzed)
        
        # Identify value
        value_opportunities = orchestrator._identify_value_opportunities(incentive_adjusted)
        
        print(f"\n🎯 SAMPLE RESULTS:")
        print(f"  • Props processed: {len(prop_inputs)}")
        print(f"  • Value opportunities: {len(value_opportunities)}")
        
        for prop in value_opportunities:
            edge = prop.metadata.get("edge_percent", 0)
            confidence = prop.metadata.get("confidence", 0)
            print(f"  • {prop.player}: {edge:+.1f}% edge, {confidence:.0f}% confidence")
        
        print(f"\n✅ Sample analysis complete!")
        
    except Exception as e:
        print(f"❌ Sample analysis error: {e}")

def main():
    """Main verification function"""
    print("🏈 VENICE INTELLIGENCE SYSTEM - VERIFICATION SUITE")
    print("="*65)
    print("Testing all intelligence layers for NFL 2025 season")
    
    if not INTELLIGENCE_LAYERS_AVAILABLE:
        print("\n❌ Intelligence layers not available - check imports")
        return
    
    # Run verification
    results = verify_intelligence_layers()
    
    # Run sample analysis if system is ready
    if results["system_ready"]:
        run_sample_analysis()
    
    print(f"\n🎉 VERIFICATION COMPLETE")
    
    return results

if __name__ == "__main__":
    main()