#!/bin/bash

# Fix Browser Lock Issues
# Kills all browser processes and removes lock files

echo "╔══════════════════════════════════════════════════════════╗"
echo "║         🔧 FIXING BROWSER LOCK ISSUE                    ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# 1. Kill browser processes
echo "1️⃣  Killing browser processes..."
pkill -f "chrome.*linkedin_browser_data" 2>/dev/null
pkill -f "chromium.*linkedin_browser_data" 2>/dev/null
sleep 2
echo "   ✅ Browser processes killed"

# 2. Remove lock files
echo ""
echo "2️⃣  Removing lock files..."
rm -rf ~/.linkedin_browser_data/SingletonLock \
       ~/.linkedin_browser_data/SingletonSocket \
       ~/.linkedin_browser_data/SingletonCookie 2>/dev/null
echo "   ✅ Lock files removed"

# 3. Check cron status
echo ""
echo "3️⃣  Checking cron status..."
if crontab -l 2>/dev/null | grep -q "^# DISABLED:.*linkedin"; then
    echo "   ✅ Cron is disabled (good for manual testing)"
elif crontab -l 2>/dev/null | grep -q "linkedin_hiring_monitor"; then
    echo "   ⚠️  Cron is ENABLED"
    echo "   💡 To disable for manual testing: ./toggle_cron.sh"
else
    echo "   ℹ️  No cron job found"
fi

echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║                    ✅ FIXED!                             ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "You can now run:"
echo "  ./RUN_HIRING_AUTOMATION.sh"
echo "  python3 linkedin_comment_playwright.py"
echo ""



