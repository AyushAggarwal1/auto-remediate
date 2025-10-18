#!/bin/bash

# Real-time Remediation Monitor
# Shows what's happening as tickets are processed

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║          Auto-Remediation Progress Monitor                    ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${CYAN}📊 Monitoring remediation activity...${NC}"
echo -e "${CYAN}Press Ctrl+C to stop${NC}"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if server is running
if ! curl -s http://localhost:5000/health > /dev/null 2>&1; then
    echo -e "${RED}❌ Server is not running!${NC}"
    echo "Start with: ./start_with_webhook.sh"
    exit 1
fi

# Monitor logs with filtering for important events
tail -f server.log 2>/dev/null | while read line; do
    case "$line" in
        *"Processing ticket"*)
            echo -e "${GREEN}🎯 $line${NC}"
            ;;
        *"marked for remediation"*)
            echo -e "${GREEN}▶️  $line${NC}"
            ;;
        *"Analyzing"*)
            echo -e "${BLUE}🔍 $line${NC}"
            ;;
        *"Remediation type"*)
            echo -e "${CYAN}📋 $line${NC}"
            ;;
        *"Remediating"*)
            echo -e "${YELLOW}⚙️  $line${NC}"
            ;;
        *"Successfully"*)
            echo -e "${GREEN}✅ $line${NC}"
            ;;
        *"Failed"*|*"Error"*|*"failed"*)
            echo -e "${RED}❌ $line${NC}"
            ;;
        *"webhook"*|*"Webhook"*)
            echo -e "${BLUE}📥 $line${NC}"
            ;;
        *"comment"*)
            echo -e "${CYAN}💬 $line${NC}"
            ;;
        *)
            # Show all lines but dimmed
            if [[ ! -z "$line" ]]; then
                echo "$line"
            fi
            ;;
    esac
done

