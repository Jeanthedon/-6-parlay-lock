#!/usr/bin/env python3#!/usr/bin/env python3

""""""

Final, Definitive System Health Check.Final, Definitive System Health Check.

This script provides a reliable, multi-point inspection of the 6 Parlay Lock system.This script provides a reliable, multi-point inspection of the 6 Parlay Lock system.

""""""

import sysimport sys

import osimport os

import importlibimport importlib

import importlib.metadataimport importlib.metadata

from datetime import datetimefrom datetime import datetime



def check_dependencies():def check_dependencies():

    """[1/4] Verifies all required Python packages are installed."""    """[1/4] Verifies all required Python packages are installed."""

    print("\n[1/4] Verifying Python dependencies...")    print("\n[1/4] Verifying Python dependencies...")

    required = {'pandas', 'numpy', 'python-dotenv', 'fastapi', 'uvicorn', 'pydantic'}    required = {'pandas', 'numpy', 'python-dotenv', 'fastapi', 'uvicorn', 'pydantic'}

    missing = set()    missing = set()

        

    for package in sorted(required):    for package in sorted(required):

        try:        try:

            importlib.metadata.version(package)            importlib.metadata.version(package)

            print(f"  ✅ {package} - Installed")            print(f"  ✅ {package} - Installed")

        except importlib.metadata.PackageNotFoundError:        except importlib.metadata.PackageNotFoundError:

            missing.add(package)            missing.add(package)

            print(f"  ❌ {package} - MISSING")            print(f"  ❌ {package} - MISSING")



    if missing:    if missing:

        print(f"\nError: Missing packages. Please install them: python3 -m pip install {' '.join(sorted(missing))}")        print(f"\nError: Missing packages. Please install them: python3 -m pip install {' '.join(sorted(missing))}")

    return not missing    return not missing



def check_data_files():def check_data_files():

    """[2/4] Verifies that essential data files and directories exist."""    """[2/4] Verifies that essential data files and directories exist."""

    print("\n[2/4] Verifying critical files and directories...")    print("\n[2/4] Verifying critical files and directories...")

    paths = {    paths = {

        "data/": os.path.isdir,        "data/": os.path.isdir,

        "deployment_results/": os.path.isdir,        "deployment_results/": os.path.isdir,

        "data/nfl_props.csv": os.path.isfile,        "data/nfl_props.csv": os.path.isfile,

    }    }

    errors = []    errors = []

    for path, check in paths.items():    for path, check in paths.items():

        if not check(path):        if not check(path):

            errors.append(path)            errors.append(path)

            print(f"  ❌ {path} - MISSING")            print(f"  ❌ {path} - MISSING")

        else:        else:

            print(f"  ✅ {path} - Found")            print(f"  ✅ {path} - Found")

    return not errors    return not errors



def check_core_imports():def check_core_imports():

    """[3/4] Verifies that core system classes can be imported correctly."""    """[3/4] Verifies that core system classes can be imported correctly."""

    print("\n[3/4] Verifying core class imports...")    print("\n[3/4] Verifying core class imports...")

    imports = {    imports = {

        'live_betting_system': 'LiveBettingSystem',        'live_betting_system': 'LiveBettingSystem',

        'enhanced_system': 'EnhancedSystem',        'enhanced_system': 'EnhancedSystem',

        'optimized_6_parlay_system': 'OptimizedSixParlaySystem',        'optimized_6_parlay_system': 'OptimizedSixParlaySystem',

    }    }

    errors = []    errors = []

    for module_name, class_name in imports.items():    for module_name, class_name in imports.items():

        try:        try:

            module = importlib.import_module(module_name)            module = importlib.import_module(module_name)

            if not hasattr(module, class_name):            if not hasattr(module, class_name):

                errors.append(f"Class '{class_name}' not found in '{module_name}.py'.")                errors.append(f"Class '{class_name}' not found in '{module_name}.py'.")

                print(f"  ❌ {module_name}.py -> {class_name} - CLASS NOT FOUND")                print(f"  ❌ {module_name}.py -> {class_name} - CLASS NOT FOUND")

            else:            else:

                print(f"  ✅ {module_name}.py -> {class_name}")                print(f"  ✅ {module_name}.py -> {class_name}")

        except ImportError:        except ImportError:

            errors.append(f"Module '{module_name}.py' not found.")            errors.append(f"Module '{module_name}.py' not found.")

            print(f"  ❌ {module_name}.py - MODULE NOT FOUND")            print(f"  ❌ {module_name}.py - MODULE NOT FOUND")

    return not errors    return not errors



def run_initialization_test():def run_initialization_test():

    """[4/4] Performs a quick initialization test of the main parlay system."""    """[4/4] Performs a quick initialization test of the main parlay system."""

    print("\n[4/4] Running quick system initialization test...")    print("\n[4/4] Running quick system initialization test...")

    try:    try:

        from optimized_6_parlay_system import OptimizedSixParlaySystem        from optimized_6_parlay_system import OptimizedSixParlaySystem

        system = OptimizedSixParlaySystem(total_bankroll=100)        system = OptimizedSixParlaySystem(total_bankroll=100)

        print("  ✅ OptimizedSixParlaySystem initialized successfully.")        print("  ✅ OptimizedSixParlaySystem initialized successfully.")

        return True        return True

    except Exception as e:    except Exception as e:

        print(f"  ❌ Failed to initialize OptimizedSixParlaySystem: {e}")        print(f"  ❌ Failed to initialize OptimizedSixParlaySystem: {e}")

        return False        return False



def main():def main():

    """Runs all health checks and provides a clear summary of the system's status."""    """Runs all health checks and provides a clear summary of the system's status."""

    print("=" * 60)    print("=" * 60)

    print("🏈 FINAL, DEFINITIVE SYSTEM HEALTH CHECK 🏈")    print("🏈 FINAL, DEFINITIVE SYSTEM HEALTH CHECK 🏈")

    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    print(f"🐍 Python Executable: {sys.executable}")    print("=" * 60)

    print("=" * 60)

    # Need datetime for the header

    results = {    from datetime import datetime

        "Dependencies": check_dependencies(),

        "Data Files": check_data_files(),    results = {

        "Core Imports": check_core_imports(),        "Dependencies": check_dependencies(),

        "Initialization Test": run_initialization_test(),        "Data Files": check_data_files(),

    }        "Core Imports": check_core_imports(),

        "Initialization Test": run_initialization_test(),

    print("\n" + "=" * 60)    }

    print("📊 HEALTH CHECK SUMMARY")

    print("-" * 60)    print("\n" + "=" * 60)

    print("📊 HEALTH CHECK SUMMARY")

    all_passed = True    print("-" * 60)

    for check, result in results.items():

        status = "✅ PASSED" if result else "❌ FAILED"    all_passed = True

        print(f"{check:<25} | {status}")    for check, result in results.items():

        if not result:        status = "✅ PASSED" if result else "❌ FAILED"

            all_passed = False        print(f"{check:<25} | {status}")

        if not result:

    print("=" * 60)            all_passed = False

    if all_passed:

        print("\n🎉 SYSTEM HEALTHY! All checks passed. Ready for operations.")    print("=" * 60)

        sys.exit(0)    if all_passed:

    else:        print("\n🎉 SYSTEM HEALTHY! All checks passed. Ready for operations.")

        print("\n🚨 SYSTEM UNHEALTHY! Please fix the failed checks above.")        sys.exit(0)

        sys.exit(1)    else:

        print("\n🚨 SYSTEM UNHEALTHY! Please fix the failed checks above.")

if __name__ == "__main__":        sys.exit(1)

    main()

if __name__ == "__main__":
    main()
