#!/bin/bash
# Setup Daily Data Refresh Cron Job
# This script configures a cron job to automatically refresh NFL prop data daily at noon

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/automate_data_ingestion.py"
LOG_FILE="$SCRIPT_DIR/logs/data_refresh.log"
CRON_TIME="0 12 * * *"  # Daily at 12:00 PM

# Create logs directory if it doesn't exist
mkdir -p "$SCRIPT_DIR/logs"

# Create the cron command
CRON_CMD="$CRON_TIME cd \"$SCRIPT_DIR\" && python3 \"$PYTHON_SCRIPT\" >> \"$LOG_FILE\" 2>&1"

echo "=================================================="
echo "NFL Prop Data - Daily Refresh Setup"
echo "=================================================="
echo ""
echo "This will set up automatic daily data refresh at 12:00 PM"
echo ""
echo "Script: $PYTHON_SCRIPT"
echo "Log file: $LOG_FILE"
echo ""

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "$PYTHON_SCRIPT"; then
    echo "⚠️  Cron job already exists for this script."
    echo ""
    echo "Current cron jobs:"
    crontab -l | grep "$PYTHON_SCRIPT"
    echo ""
    read -p "Remove and reinstall? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Remove existing cron job
        crontab -l | grep -v "$PYTHON_SCRIPT" | crontab -
        echo "✅ Removed existing cron job"
    else
        echo "❌ Setup cancelled"
        exit 0
    fi
fi

# Add new cron job
(crontab -l 2>/dev/null; echo "$CRON_CMD") | crontab -

echo ""
echo "✅ Cron job installed successfully!"
echo ""
echo "📋 Verification:"
crontab -l | grep "$PYTHON_SCRIPT"
echo ""
echo "📊 To view refresh logs:"
echo "   tail -f $LOG_FILE"
echo ""
echo "🗑️  To remove this cron job later:"
echo "   crontab -e"
echo "   (then delete the line containing automate_data_ingestion.py)"
echo ""
echo "=================================================="
