#!/bin/bash

# Edge Browser Automation - Complete Setup & Run Script

echo "=========================================="
echo "    Edge Browser Automation Setup"
echo "=========================================="
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. Creating template..."
    cat > .env << 'EOF'
# Add your Google Gemini API key here
GEMINI_API_KEY=your_gemini_api_key_here
EOF
    echo "✓ Created .env file"
    echo ""
    echo "❌ Please edit the .env file and add your API key:"
    echo "   nano .env"
    echo ""
    echo "Get your Gemini API key from: https://aistudio.google.com/app/apikey"
    echo "Then run this script again."
    exit 1
fi

# Check if API key is set
if grep -q "your_gemini_api_key_here" .env; then
    echo "❌ Please update your API key in the .env file"
    echo "   nano .env"
    echo ""
    echo "Get your Gemini API key from: https://aistudio.google.com/app/apikey"
    exit 1
fi

echo "✓ Found .env file with API key"
echo ""

# Check if computer server is running
echo "Checking if computer server is running..."
if ! curl -s http://localhost:7777/health > /dev/null 2>&1; then
    echo ""
    echo "❌ Computer server is not running!"
    echo ""
    echo "Please open a NEW terminal and run:"
    echo "   cd $(pwd)"
    echo "   python -m computer_server"
    echo ""
    echo "Then run this script again."
    exit 1
fi

echo "✓ Computer server is running"
echo ""

# Test connection
echo "Testing connection to computer server..."
python test_connection.py

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Connection test failed. Please check the error above."
    exit 1
fi

echo ""
echo "=========================================="
echo "   Ready to Run Edge Automation!"
echo "=========================================="
echo ""
echo "Please ensure:"
echo "  1. ✓ Computer server is running (checked above)"
echo "  2. ✓ Edge browser is open"
echo "  3. ✓ You're on https://people.qlu.ai/search/conversation/new"
echo ""
read -p "Press Enter when ready, or Ctrl+C to cancel..."
echo ""

# Run the automation
echo "Starting automation..."
python edge_browser_automation.py

echo ""
echo "=========================================="
echo "           Automation Complete!"
echo "=========================================="

