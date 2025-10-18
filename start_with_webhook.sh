#!/bin/bash

# Automated Setup Script for Webhook Testing
# This script helps you get everything running for webhook testing

set -e

echo "============================================================"
echo "Auto-Remediation System - Webhook Setup"
echo "============================================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if ngrok is installed
echo "1. Checking ngrok installation..."
if ! command -v ngrok &> /dev/null; then
    echo -e "${YELLOW}⚠️  ngrok is not installed${NC}"
    echo ""
    echo "To install ngrok:"
    echo "  cd ~"
    echo "  wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz"
    echo "  tar xvzf ngrok-v3-stable-linux-amd64.tgz"
    echo "  sudo mv ngrok /usr/local/bin/"
    echo ""
    echo "Or visit: https://ngrok.com/download"
    echo ""
    read -p "Press Enter to continue without ngrok (local testing only)..."
else
    echo -e "${GREEN}✅ ngrok is installed${NC}"
    
    # Start ngrok in background
    echo ""
    echo "2. Starting ngrok tunnel..."
    pkill -f ngrok || true
    ngrok http 5000 > /dev/null &
    NGROK_PID=$!
    sleep 3
    
    # Get ngrok URL
    NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | grep -o '"public_url":"https://[^"]*' | cut -d'"' -f4)
    
    if [ -n "$NGROK_URL" ]; then
        echo -e "${GREEN}✅ ngrok tunnel created${NC}"
        echo ""
        echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        echo -e "${GREEN}Your Webhook URL:${NC}"
        echo ""
        echo "  $NGROK_URL/webhook/jira"
        echo ""
        echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        echo ""
        echo "📋 Copy this URL and add it to Jira:"
        echo "   1. Go to: https://accu-knox.atlassian.net"
        echo "   2. Settings ⚙️ → System → WebHooks"
        echo "   3. Create WebHook with above URL"
        echo "   4. Select event: Issue → updated"
        echo ""
    else
        echo -e "${RED}❌ Failed to start ngrok${NC}"
    fi
fi

# Check virtual environment
echo ""
echo "3. Checking Python environment..."
if [ ! -d ".automen" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found${NC}"
    echo "Creating virtual environment..."
    python3 -m venv .automen
fi

# Activate virtual environment
source .automen/bin/activate
echo -e "${GREEN}✅ Virtual environment activated${NC}"

# Check dependencies
echo ""
echo "4. Checking dependencies..."
pip install -q -r requirements.txt
echo -e "${GREEN}✅ Dependencies installed${NC}"

# Check .env file
echo ""
echo "5. Checking configuration..."
if [ ! -f ".env" ]; then
    echo -e "${RED}❌ .env file not found${NC}"
    echo "Please create .env file with your credentials"
    exit 1
fi

# Test connections
echo -e "${GREEN}✅ Configuration found${NC}"
echo ""
echo "6. Testing connections..."
python scripts/test_connection.py | grep -E "✅|❌|⚠️"

echo ""
echo "============================================================"
echo "Starting Application..."
echo "============================================================"
echo ""
echo "The server will start on: http://localhost:5000"
if [ -n "$NGROK_URL" ]; then
    echo "Public URL (for Jira): $NGROK_URL"
fi
echo ""
echo "Logs will appear below..."
echo "Press Ctrl+C to stop"
echo ""
echo "============================================================"
echo ""

# Start the application
python main.py

# Cleanup on exit
trap "pkill -f ngrok" EXIT

