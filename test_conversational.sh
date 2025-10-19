#!/bin/bash
# Quick test script for conversational interface

echo "🎤 Testing Sports Dukes Conversational Interface..."
echo ""
echo "This will test the talk_to_system.py with automated commands"
echo ""

cd "/Volumes/Million Plug/6 parlay lock "

# Test 1: Check bankroll
echo "Test 1: Checking bankroll..."
echo "bankroll" | python3 GitHub/talk_to_system.py 2>&1 | head -20

echo ""
echo "Test 2: Showing system status..."
echo "status" | python3 GitHub/talk_to_system.py 2>&1 | head -20

echo ""
echo "✅ Conversational interface test complete!"
echo ""
echo "To use interactively:"
echo "  python3 GitHub/talk_to_system.py"
echo ""
echo "Available commands:"
echo "  - 'bankroll' - Check current bankroll"
echo "  - 'what's hittin' - Generate parlays"
echo "  - 'log win LOCK2 $25' - Record a win"
echo "  - 'log loss LOCK3 $4' - Record a loss"
echo "  - 'quit' - Exit"
