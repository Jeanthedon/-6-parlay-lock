#!/bin/bash
# NFL BETTING PIPELINE - Production Runner
# This script ensures data integrity before running betting calculations

set -e  # Exit on any error

echo "╔════════════════════════════════════════════════════════════╗"
echo "║        NFL 6-PARLAY BETTING PIPELINE - PRODUCTION          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: Data Integrity Check (FAIL FAST if critical data missing)
echo "📊 STEP 1: Validating data integrity..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 data_integrity_nfl.py

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ DATA VALIDATION FAILED - Pipeline aborted"
    echo "   Fix data issues and try again"
    echo ""
    exit 1
fi

echo ""
echo "✅ Data validation passed - proceeding to betting calculations"
echo ""

# Step 2: Run the optimized 6-parlay system
echo "🎯 STEP 2: Building 6-parlay locks..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 optimized_6_parlay_system.py

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Parlay building failed"
    echo ""
    exit 1
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                 PIPELINE COMPLETE ✅                        ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "📁 Results saved to: deployment_results/"
echo "📄 Logs saved to: logs/"
echo ""
