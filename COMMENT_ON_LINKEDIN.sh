#!/bin/bash
# Easy LinkedIn commenting script

echo "=========================================="
echo "💬 LINKEDIN COMMENT AUTOMATION (PLAYWRIGHT)"
echo "=========================================="
echo ""
echo "Paste the LinkedIn post URL:"
echo ""
read -p "URL: " POST_URL

if [ -z "$POST_URL" ]; then
    echo "No URL provided! Running in manual navigation mode..."
    POST_URL=""
fi

echo ""
echo "Choose comment style:"
echo "  1) thoughtful (default)"
echo "  2) supportive"
echo "  3) insightful"
echo "  4) questioning"
echo "  5) congratulatory"
echo ""
read -p "Choice (1-5): " STYLE_CHOICE

case $STYLE_CHOICE in
    2) STYLE="supportive";;
    3) STYLE="insightful";;
    4) STYLE="questioning";;
    5) STYLE="congratulatory";;
    *) STYLE="thoughtful";;
esac

echo ""
echo "🤖 Generating and posting comment..."
echo ""

if [ -z "$POST_URL" ]; then
    python /home/qlu/Documents/cua-qlu/linkedin_comment_playwright.py --style "$STYLE"
else
    python /home/qlu/Documents/cua-qlu/linkedin_comment_playwright.py --post-url "$POST_URL" --style "$STYLE"
fi
