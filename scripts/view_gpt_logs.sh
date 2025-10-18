#!/bin/bash

# Script to view GPT prompts and responses from logs

echo "╔═══════════════════════════════════════════════════════════════════════════╗"
echo "║                    GPT PROMPTS & RESPONSES VIEWER                         ║"
echo "╚═══════════════════════════════════════════════════════════════════════════╝"
echo ""

if [ ! -f "server.log" ]; then
    echo "❌ server.log not found!"
    echo "Make sure the server is running and has processed at least one ticket."
    exit 1
fi

echo "📋 Extracting GPT interactions from logs..."
echo ""

# Extract GPT sections from logs
awk '
    /^=+$/ {
        if (in_section) {
            print line_buffer
            print ""
            line_buffer = ""
            in_section = 0
        } else {
            in_section = 1
            line_buffer = $0
        }
        next
    }
    in_section {
        line_buffer = line_buffer "\n" $0
    }
' server.log | grep -A 1000 "GPT" || echo "No GPT logs found yet. Process a ticket first!"

echo ""
echo "💡 TIP: To see live GPT interactions, run:"
echo "   tail -f server.log | grep -A 50 'GPT'"
