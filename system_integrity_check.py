#!/usr/bin/env python3
"""
System Integrity Check.
A definitive, reliable, multi-point inspection of the 6 Parlay Lock system.
This script is designed to be self-aware of its location to avoid pathing issues.
"""
import sys
import os
import importlib
import importlib.metadata
from datetime import datetime

def main():
    """Runs all health checks and provides a clear summary of the system's status."""
    # --- Critical: Change to the script's directory ---
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(script_dir)
    except Exception as e:
        print(f"CRITICAL ERROR: Could not change directory to the script's location.")
        print(f"  Details: {e}")
        sys.exit(1)

    print("=" * 60)
    print("🏈 SYSTEM INTEGRITY CHECK 🏈")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🐍 Python Executable: {sys.executable}")
    print(f"📂 Running from CWD: {os.getcwd()}")
    print("=" * 60)

    results = {
        "Dependencies": check_dependencies(),
        "Data Files": check_data_files(),
        "Core Imports": check_core_imports(),
        "Initialization Test": run_initialization_test(),
    }

    print("\n" + "=" * 60)
    print("📊 INTEGRITY CHECK SUMMARY")
    print("-" * 60)

    all_passed = True
    for check, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{check:<25} | {status}")
        if not result:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("\n🎉 SYSTEM HEALTHY! All checks passed. Ready for operations.")
        sys.exit(0)
    else:
        print("\n🚨 SYSTEM UNHEALTHY! Please fix the failed checks above.")
        sys.exit(1)

def check_dependencies():
    """[1/4] Verifies all required Python packages are installed."""
    print("\n[1/4] Verifying Python dependencies...")
    required = {'pandas', 'numpy', 'python-dotenv', 'fastapi', 'uvicorn', 'pydantic'}
    missing = set()
    
    for package in sorted(required):
        try:
            importlib.metadata.version(package)
            print(f"  ✅ {package} - Installed")
        except importlib.metadata.PackageNotFoundError:
            missing.add(package)
            print(f"  ❌ {package} - MISSING")

    if missing:
        print(f"\nError: Missing packages. Please install them: python3 -m pip install {' '.join(sorted(missing))}")
    return not missing

def check_data_files():
    """[2/4] Verifies that essential data files and directories exist."""
    print("\n[2/4] Verifying critical files and directories...")
    paths = {
        "data/": os.path.isdir,
        "deployment_results/": os.path.isdir,
        "data/nfl_props.csv": os.path.isfile,
    }
    errors = []
    for path, check in paths.items():
        if not check(path):
            errors.append(path)
            print(f"  ❌ {path} - MISSING")
        else:
            print(f"  ✅ {path} - Found")
    return not errors

def check_core_imports():
    """[3/4] Verifies that core system classes can be imported correctly."""
    print("\n[3/4] Verifying core class imports...")
    imports = {
        'live_betting_system': 'LiveBettingSystem',
        'enhanced_system': 'EnhancedSystem',
        'optimized_6_parlay_system': 'OptimizedSixParlaySystem',
    }
    errors = []
    for module_name, class_name in imports.items():
        try:
            module = importlib.import_module(module_name)
            if not hasattr(module, class_name):
                errors.append(f"Class '{class_name}' not found in '{module_name}.py'.")
                print(f"  ❌ {module_name}.py -> {class_name} - CLASS NOT FOUND")
            else:
                print(f"  ✅ {module_name}.py -> {class_name}")
        except ImportError as e:
            errors.append(f"Module '{module_name}.py' not found: {e}")
            print(f"  ❌ {module_name}.py - MODULE NOT FOUND")
    return not errors

def run_initialization_test():
    """[4/4] Performs a quick initialization test of the main parlay system."""
    print("\n[4/4] Running quick system initialization test...")
    try:
        from optimized_6_parlay_system import OptimizedSixParlaySystem
        system = OptimizedSixParlaySystem(total_bankroll=100)
        print("  ✅ OptimizedSixParlaySystem initialized successfully.")
        return True
    except Exception as e:
        print(f"  ❌ Failed to initialize OptimizedSixParlaySystem: {e}")
        return False

if __name__ == "__main__":
    main()
