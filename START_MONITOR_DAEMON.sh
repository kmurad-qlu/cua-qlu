#!/bin/bash

# LinkedIn Hiring Monitor Daemon Launcher
# ========================================
# Starts the continuous monitoring daemon

echo "=============================================="
echo "🤖 LINKEDIN HIRING MONITOR DAEMON"
echo "=============================================="
echo ""
echo "This will start continuous monitoring that:"
echo "  ✅ Checks for new comments every 60 seconds"
echo "  ✅ Extracts email addresses from comments"
echo "  ✅ Sends personalized outreach emails"
echo "  ✅ Tracks sent emails (no duplicates)"
echo "  ✅ Logs everything to hiring_data/monitor_log.txt"
echo ""
echo "⚠️  IMPORTANT:"
echo "  - You must have posted a job first"
echo "  - The daemon will run continuously"
echo "  - Press Ctrl+C to stop"
echo ""
echo "=============================================="
echo ""

read -p "Continue? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Cancelled."
    exit 0
fi

echo ""
echo "🚀 Starting daemon..."
echo ""

# Run the daemon
python3 linkedin_hiring_monitor_daemon.py



