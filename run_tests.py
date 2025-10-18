"""
Master test runner for the 6 Parlay Lock System
Runs all test suites and generates a comprehensive report
"""
import unittest
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import test modules
from tests.test_core_system import (
    TestOptimizedSixParlaySystem,
    TestLegDataModel,
    TestDataLoading
)
from tests.test_conversational_interface import (
    TestConversationalInterface,
    TestMemorySystem,
    TestStyleFormatting,
    TestAdvancedCommands
)


def run_all_tests(verbosity=2):
    """
    Run all test suites and generate a report
    
    Args:
        verbosity: Test output verbosity (0=quiet, 1=normal, 2=verbose)
    
    Returns:
        TestResult object
    """
    print("=" * 70)
    print("🧪 6 PARLAY LOCK SYSTEM - AUTOMATED TEST SUITE")
    print("=" * 70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    print("Loading test suites...")
    
    # Core system tests
    suite.addTests(loader.loadTestsFromTestCase(TestOptimizedSixParlaySystem))
    suite.addTests(loader.loadTestsFromTestCase(TestLegDataModel))
    suite.addTests(loader.loadTestsFromTestCase(TestDataLoading))
    print("  ✅ Core system tests loaded")
    
    # Conversational interface tests
    suite.addTests(loader.loadTestsFromTestCase(TestConversationalInterface))
    suite.addTests(loader.loadTestsFromTestCase(TestMemorySystem))
    suite.addTests(loader.loadTestsFromTestCase(TestStyleFormatting))
    suite.addTests(loader.loadTestsFromTestCase(TestAdvancedCommands))
    print("  ✅ Conversational interface tests loaded")
    
    print(f"\nRunning {suite.countTestCases()} tests...\n")
    print("-" * 70)
    
    # Run tests with custom runner
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(suite)
    
    # Generate summary report
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)
    passed = total_tests - failures - errors - skipped
    
    print(f"Total Tests:     {total_tests}")
    print(f"✅ Passed:       {passed}")
    print(f"❌ Failed:       {failures}")
    print(f"🔥 Errors:       {errors}")
    print(f"⏭️  Skipped:      {skipped}")
    
    if result.wasSuccessful():
        print("\n🎉 ALL TESTS PASSED!")
        success_rate = 100.0
    else:
        success_rate = (passed / total_tests * 100) if total_tests > 0 else 0
        print(f"\n⚠️  SOME TESTS FAILED (Success Rate: {success_rate:.1f}%)")
    
    print("=" * 70)
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    return result


def generate_coverage_report():
    """
    Generate a simple coverage report showing which components are tested
    """
    print("\n" + "=" * 70)
    print("📈 TEST COVERAGE REPORT")
    print("=" * 70)
    
    coverage = {
        "Core Parlay System": {
            "OptimizedSixParlaySystem": ["✅ Initialization", "✅ Kelly sizing", "✅ Tier config"],
            "Data Loading": ["✅ CSV loading", "✅ Error handling"],
            "Confidence Calculations": ["✅ String conversion", "✅ Edge calculation"]
        },
        "Data Models": {
            "Leg": ["✅ Creation", "✅ Immutability"]
        },
        "Conversational Interface": {
            "Intent Parsing": ["✅ Bankroll", "✅ Quit", "✅ Help", "✅ Log wins/losses"],
            "Memory System": ["✅ Load", "✅ Save", "✅ State persistence"],
            "Style Formatting": ["✅ Tone wrapping", "✅ Content preservation"]
        }
    }
    
    for category, components in coverage.items():
        print(f"\n{category}:")
        for component, tests in components.items():
            print(f"  {component}:")
            for test in tests:
                print(f"    {test}")
    
    print("\n" + "=" * 70)


if __name__ == '__main__':
    # Run all tests
    result = run_all_tests(verbosity=2)
    
    # Generate coverage report
    generate_coverage_report()
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)
