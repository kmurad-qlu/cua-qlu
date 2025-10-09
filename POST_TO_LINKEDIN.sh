#!/bin/bash
# Easy LinkedIn posting script

echo "=========================================="
echo "📱 LINKEDIN POST AUTOMATION (PLAYWRIGHT)"
echo "=========================================="
echo ""
echo "What do you want to post about?"
echo ""
read -p "Topic: " TOPIC

if [ -z "$TOPIC" ]; then
    echo "No topic provided!"
    exit 1
fi

echo ""
echo "🤖 Generating and posting..."
echo ""

python /home/qlu/Documents/cua-qlu/linkedin_playwright_bot.py "$TOPIC"
