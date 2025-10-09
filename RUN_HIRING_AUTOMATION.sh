#!/bin/bash

# LinkedIn Hiring Automation Launcher
# ====================================

echo "=============================================="
echo "🎯 LINKEDIN HIRING AUTOMATION"
echo "=============================================="
echo ""
echo "Select interface:"
echo "1. GUI (Graphical Interface) - Recommended"
echo "2. Terminal (Command Line)"
echo "3. Exit"
echo ""
read -p "Enter choice (1-3): " choice

case $choice in
    1)
        echo ""
        echo "🚀 Launching GUI..."
        python3 linkedin_hiring_gui.py
        ;;
    2)
        echo ""
        echo "🚀 Launching Terminal Interface..."
        python3 linkedin_hiring_automation.py
        ;;
    3)
        echo "Goodbye!"
        exit 0
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac



