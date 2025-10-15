#!/bin/bash
# Quick Start: NFL Props Pressure Testing Framework
# Run comprehensive pressure tests on the 6 Parlay Lock system

echo "🏈 NFL Props Pressure Testing Framework"
echo "========================================="
echo ""

# Check if config exists
if [ ! -f "pressure_test_config.json" ]; then
    echo "⚠️  Config not found - creating default..."
    python3 -c "from nfl_props_pressure_tester import NFLPropsPressureTester; t = NFLPropsPressureTester('pressure_test_config.json')"
    echo ""
fi

# Menu
echo "Select test mode:"
echo "1. Quick Test (30 seconds - verify setup)"
echo "2. Normal Load (10 RPS for 60s)"
echo "3. Game Day Load (50 RPS for 180s)"
echo "4. Full Test Suite (all scenarios)"
echo "5. Find Breaking Point"
echo ""
read -p "Enter choice [1-5]: " choice

case $choice in
    1)
        echo ""
        echo "🧪 Running Quick Test..."
        echo "  Phase 1: 5 RPS for 10s"
        echo "  Phase 2: 10 RPS for 10s"
        echo "  Phase 3: 20 RPS for 10s"
        echo ""
        
        # Create quick test config
        cat > quick_test_config.json << EOF
{
  "target_system": {
    "mode": "local",
    "script_path": "optimized_6_parlay_system.py"
  },
  "test_parameters": {
    "max_concurrent_connections": 50,
    "request_timeout": 10,
    "stop_on_failure": false,
    "collect_detailed_metrics": true
  },
  "load_profiles": {
    "quick_test": {
      "rps": 5,
      "duration_seconds": 10
    }
  }
}
EOF
        
        python3 nfl_props_pressure_tester.py --config quick_test_config.json
        ;;
    
    2)
        echo ""
        echo "📊 Running Normal Load Test..."
        echo "  10 RPS sustained for 60 seconds"
        echo ""
        python3 nfl_props_pressure_tester.py
        ;;
    
    3)
        echo ""
        echo "🏈 Running Game Day Load Test..."
        echo "  50 RPS sustained for 180 seconds"
        echo ""
        
        # Create game day config
        cat > game_day_config.json << EOF
{
  "target_system": {
    "mode": "local",
    "script_path": "optimized_6_parlay_system.py"
  },
  "test_parameters": {
    "max_concurrent_connections": 100,
    "request_timeout": 10,
    "stop_on_failure": false
  },
  "load_profiles": {
    "game_day": {
      "rps": 50,
      "duration_seconds": 180
    }
  }
}
EOF
        
        python3 nfl_props_pressure_tester.py --config game_day_config.json
        ;;
    
    4)
        echo ""
        echo "🔥 Running Full Test Suite..."
        echo "  This will take 30-40 minutes"
        echo "  Scenarios: Warmup, Normal, Game Day, Sunday Surge, Super Bowl, Breaking Point, Recovery"
        echo ""
        read -p "Continue? (y/n): " confirm
        
        if [ "$confirm" == "y" ]; then
            python3 nfl_props_pressure_tester.py
        else
            echo "Cancelled."
            exit 0
        fi
        ;;
    
    5)
        echo ""
        echo "🔍 Finding Breaking Point..."
        echo "  Starting at 10 RPS, increasing by 50% every 30s"
        echo "  Stops when error rate > 5%"
        echo ""
        
        # Create breaking point config
        cat > breaking_point_config.json << EOF
{
  "target_system": {
    "mode": "local",
    "script_path": "optimized_6_parlay_system.py"
  },
  "test_parameters": {
    "max_concurrent_connections": 500,
    "request_timeout": 10,
    "stop_on_failure": true
  }
}
EOF
        
        python3 nfl_props_pressure_tester.py --config breaking_point_config.json
        ;;
    
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "✅ Test complete!"
echo ""
echo "📄 Check results:"
echo "  - JSON report: pressure_test_report_*.json"
echo "  - Console output above"
echo ""
