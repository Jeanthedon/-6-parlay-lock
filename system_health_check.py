#!/usr/bin/env python3
"""
System Health Check - Verify everything is running smoothly
"""

import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if all required packages are installed"""
    print("🔍 Checking Python Dependencies...")
    
    required = {
        'pandas': 'pandas',
        'numpy': 'numpy', 
        'dotenv': 'python-dotenv',
        'fastapi': 'fastapi',
        'uvicorn': 'uvicorn',
        'pydantic': 'pydantic'
    }
    
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Install missing packages:")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    print("✅ All dependencies installed\n")
    return True

def check_data_files():
    """Check if critical data files exist"""
    print("🔍 Checking Data Files...")
    
    files = {
        'data/nfl_props.csv': '927 NFL props',
        'data/override/calibration_config.json': 'Confidence settings',
        'data/bankroll.json': 'Bankroll tracking',
        'deployment_results/sample_input.csv': 'MLB sample data (optional)'
    }
    
    missing = []
    for filepath, desc in files.items():
        if os.path.exists(filepath):
            print(f"  ✅ {filepath} - {desc}")
        else:
            if 'optional' in desc:
                print(f"  ⚠️  {filepath} - {desc}")
            else:
                print(f"  ❌ {filepath} - {desc} - MISSING")
                missing.append(filepath)
    
    if missing:
        print(f"\n⚠️  Critical files missing. System may not work properly.")
        return False
    
    print("✅ All critical data files present\n")
    return True

def check_core_modules():
    """Check if core Python modules are accessible"""
    print("🔍 Checking Core Modules...")
    
    modules = [
        'optimized_6_parlay_system',
        'confidence_override_engine',
        'bias_tracker',
        'mandatory_checks_integration',
        'parlay_builder',
        'core_nlp',
        'core_style',
        'core_memory'
    ]
    
    missing = []
    for module in modules:
        try:
            __import__(module)
            print(f"  ✅ {module}.py")
        except ImportError as e:
            print(f"  ❌ {module}.py - {e}")
            missing.append(module)
    
    if missing:
        print(f"\n⚠️  Missing modules may affect functionality")
        return False
    
    print("✅ All core modules accessible\n")
    return True

def test_main_system():
    """Test if main system can initialize"""
    print("🔍 Testing Main System...")
    
    try:
        from optimized_6_parlay_system import OptimizedSixParlaySystem
        system = OptimizedSixParlaySystem(total_bankroll=20.0, use_advanced_risk=False)
        print("  ✅ OptimizedSixParlaySystem initialized")
        print(f"  ✅ Bankroll: ${system.total_bankroll}")
        print(f"  ✅ Tiers: {len(system.confidence_tiers)}")
        print("✅ Main system operational\n")
        return True
    except Exception as e:
        print(f"  ❌ Error: {e}")
        print("⚠️  Main system failed to initialize\n")
        return False

def check_sports_dukes():
    """Check Sports Dukes subsystem"""
    print("🔍 Checking Sports Dukes Subsystem...")
    
    sd_path = Path("sports_dukes_talk_system")
    if not sd_path.exists():
        print("  ⚠️  sports_dukes_talk_system/ not found")
        return False
    
    # Check key files
    files = [
        sd_path / "app" / "main.py",
        sd_path / "app" / "core" / "intents.py",
        sd_path / "requirements.txt",
        sd_path / ".env.example"
    ]
    
    for filepath in files:
        if filepath.exists():
            print(f"  ✅ {filepath.relative_to('.')}")
        else:
            print(f"  ❌ {filepath.relative_to('.')} - MISSING")
    
    print("✅ Sports Dukes structure present\n")
    return True

def main():
    print("="*80)
    print("🏈 6 PARLAY LOCK SYSTEM - HEALTH CHECK")
    print("="*80)
    print()
    
    checks = [
        ("Dependencies", check_dependencies),
        ("Data Files", check_data_files),
        ("Core Modules", check_core_modules),
        ("Main System", test_main_system),
        ("Sports Dukes", check_sports_dukes)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} check failed: {e}\n")
            results.append((name, False))
    
    # Summary
    print("="*80)
    print("📊 HEALTH CHECK SUMMARY")
    print("="*80)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {name}")
    
    all_passed = all(r[1] for r in results)
    
    print()
    if all_passed:
        print("🎉 ALL CHECKS PASSED - System ready to use!")
        print()
        print("Quick Start Commands:")
        print("  python3 optimized_6_parlay_system.py  # Generate 6 parlays")
        print("  python3 talk_to_system.py             # Conversational CLI")
        print("  python3 parlay_builder.py             # Test parlay builder")
        return 0
    else:
        print("⚠️  Some checks failed - see details above")
        print()
        print("Fix issues and run again:")
        print("  python3 system_health_check.py")
        return 1

if __name__ == "__main__":
    sys.exit(main())
