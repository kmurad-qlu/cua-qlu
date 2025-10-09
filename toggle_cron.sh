#!/bin/bash

# Toggle LinkedIn Hiring Cron Job
# Temporarily disable/enable the cron job for manual testing

CRON_MARKER="linkedin_hiring_monitor_cron.py"

# Check if cron job is active
if crontab -l 2>/dev/null | grep -q "$CRON_MARKER"; then
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "🛑 STOPPING CRON JOB"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    # Disable by commenting out
    crontab -l | sed "/$CRON_MARKER/ s/^/# DISABLED: /" | crontab -
    
    echo "✅ Cron job disabled"
    echo ""
    echo "💡 You can now run manual commands without conflicts:"
    echo "   python3 linkedin_comment_playwright.py"
    echo "   ./RUN_HIRING_AUTOMATION.sh"
    echo ""
    echo "🔄 To re-enable, run this script again:"
    echo "   ./toggle_cron.sh"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
else
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "✅ STARTING CRON JOB"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    # Re-enable by removing comment
    crontab -l | sed "s/^# DISABLED: //" | crontab -
    
    echo "✅ Cron job enabled"
    echo ""
    echo "📊 Status:"
    crontab -l | grep "$CRON_MARKER"
    echo ""
    echo "💡 Monitoring will resume within 1 minute"
    echo ""
    echo "🛑 To disable again, run:"
    echo "   ./toggle_cron.sh"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
fi



