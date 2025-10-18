#!/bin/bash

# Quick test script to verify webhook setup

echo "🔍 Webhook Setup Verification"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if server is running
echo "1. Checking Flask server..."
if curl -s http://localhost:5000/health > /dev/null; then
    echo "   ✅ Server is running on port 5000"
else
    echo "   ❌ Server is not running"
    echo "   Start with: python main.py"
    exit 1
fi

# Check if ngrok is running
echo ""
echo "2. Checking ngrok tunnel..."
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null | grep -o '"public_url":"https://[^"]*' | cut -d'"' -f4)
if [ -n "$NGROK_URL" ]; then
    echo "   ✅ ngrok tunnel is active"
    echo "   URL: $NGROK_URL"
    echo ""
    echo "   📋 Your Webhook URL for Jira:"
    echo "   $NGROK_URL/webhook/jira"
else
    echo "   ❌ ngrok is not running"
    echo "   Start with: ngrok http 5000"
    exit 1
fi

# Test webhook endpoint
echo ""
echo "3. Testing webhook endpoint..."
RESPONSE=$(curl -s -X POST $NGROK_URL/webhook/jira \
    -H "Content-Type: application/json" \
    -d '{
        "webhookEvent": "jira:issue_updated",
        "issue": {"key": "TEST-1"},
        "changelog": {
            "items": [{
                "field": "status",
                "toString": "In Progress"
            }]
        }
    }')

if echo "$RESPONSE" | grep -q "success\|Processing\|ignored"; then
    echo "   ✅ Webhook endpoint is accessible"
    echo "   Response: $RESPONSE"
else
    echo "   ⚠️  Unexpected response: $RESPONSE"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✨ All systems ready!"
echo ""
echo "Next steps:"
echo "1. Add webhook in Jira: $NGROK_URL/webhook/jira"
echo "2. Change a ticket status to 'In Progress'"
echo "3. Watch the magic happen! 🚀"
echo ""
echo "Monitor logs: tail -f app.log"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

