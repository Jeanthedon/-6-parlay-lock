#!/usr/bin/env python3
"""
Definitive System Health Check - A reliable script to verify system integrity.
"""
import sys
import os
import importlib

def check_dependencies():
    """Checks for required Python packages."""
    print("\n[1/4] Verifying Python dependencies...")
    required = ['pandas', 'numpy', 'python-dotenv', 'fastapi', 'uvicorn', 'pydantic']
    missing = []
    for package in required:
        try:
            module_name = package.replace('-', '_')
            if package == 'python-dotenv':
                module_name = 'dotenv'
            importlib.import_module(module_name)
            print(f"  ✅ {package}")
        except ImportError:
            missing.append(package)
            print(f"  ❌ {package} - MISSING")
    if missing:
        print(f"\nError: Missing packages. Please install them: pip install {' '.join(missing)}")
    return not missing

def check_data_files():
    """Checks for essential data files and directories."""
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
    """Checks if core system classes can be imported."""
    print("\n[3/4] Verifying core class imports...")
    imports = {
        'live_betting_system': 'LiveBettingSystem',
        'enhanced_system': 'EnhancedSystem',
        # 'complete_parlay_system': 'CompleteParlaySystem',
        'optimized_6_parlay_system': 'OptimizedSixParlaySystem',
    }
    errors = []
    for module_name, class_name in imports.items():
        try:
            module = importlib.import_module(module_name)
            if not hasattr(module, class_name):
                errors.append(f"{module_name}.py: class '{class_name}' not found.")
                print(f"  ❌ {module_name}.py -> {class_name} - NOT FOUND")
            else:
                print(f"  ✅ {module_name}.py -> {class_name}")
        except ImportError:
            errors.append(f"Module '{module_name}.py' not found.")
            print(f"  ❌ {module_name}.py - MODULE NOT FOUND")
    return not errors

def run_quick_system_test():
    """Performs a quick initialization test of the main system."""
    print("\n[4/4] Running quick system initialization test...")
    try:
        from optimized_6_parlay_system import OptimizedSixParlaySystem
        system = OptimizedSixParlaySystem()
        print("  ✅ OptimizedSixParlaySystem initialized successfully.")
        return True
    except Exception as e:
        print(f"  ❌ Failed to initialize OptimizedSixParlaySystem: {e}")
        return False

def main():
    """Runs all health checks and provides a summary."""
    print("=" * 50)
    print("🏈 DEFINITIVE SYSTEM HEALTH CHECK 🏈")
    print("=" * 50)

    results = {
        "Dependencies": check_dependencies(),
        "Data Files": check_data_files(),
        "Core Imports": check_core_imports(),
        "Initialization Test": run_quick_system_test(),
    }

    print("\n" + "=" * 50)
    print("📊 HEALTH CHECK SUMMARY")
    print("-" * 50)

    all_passed = True
    for check, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{check:<20} | {status}")
        if not result:
            all_passed = False

    print("=" * 50)
    if all_passed:
        print("\n🎉 SYSTEM HEALTHY! All checks passed. Ready for operations.")
        sys.exit(0)
    else:
        print("\n🚨 SYSTEM UNHEALTHY! Please fix the failed checks above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
