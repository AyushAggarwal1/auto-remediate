#!/usr/bin/env python3
"""
Real-time Status Checker for Auto-Remediation System
Shows current activity and recent tickets processed
"""

import os
import sys
import time
from datetime import datetime, timedelta
from jira import JIRA
from dotenv import load_dotenv
import requests

load_dotenv()

def check_server_status():
    """Check if the server is running"""
    try:
        response = requests.get('http://localhost:5000/health', timeout=2)
        return response.status_code == 200
    except:
        return False

def get_recent_comments(jira, minutes=10):
    """Get tickets with recent comments from the bot"""
    try:
        # Search for recently updated issues
        jql = f'updated >= -{minutes}m ORDER BY updated DESC'
        issues = jira.search_issues(jql, maxResults=20)
        
        bot_email = os.getenv('JIRA_EMAIL')
        recent_activity = []
        
        for issue in issues:
            comments = issue.fields.comment.comments
            if not comments:
                continue
                
            # Check last few comments
            for comment in comments[-3:]:
                comment_time = datetime.strptime(comment.created[:19], '%Y-%m-%dT%H:%M:%S')
                if comment_time > datetime.now() - timedelta(minutes=minutes):
                    if comment.author.emailAddress == bot_email:
                        recent_activity.append({
                            'ticket': issue.key,
                            'title': issue.fields.summary,
                            'status': str(issue.fields.status),
                            'comment': comment.body[:100] + '...' if len(comment.body) > 100 else comment.body,
                            'time': comment.created
                        })
                        break
        
        return recent_activity
    except Exception as e:
        print(f"Error fetching recent activity: {str(e)}")
        return []

def main():
    print("\n" + "="*70)
    print("     AUTO-REMEDIATION SYSTEM - STATUS CHECK")
    print("="*70 + "\n")
    
    # 1. Server Status
    print("🖥️  Server Status:")
    server_running = check_server_status()
    if server_running:
        print("   ✅ Server is running on http://localhost:5000")
    else:
        print("   ❌ Server is NOT running")
        print("   Start with: ./start_with_webhook.sh")
        return
    
    # 2. ngrok Status
    print("\n🌐 ngrok Tunnel:")
    try:
        response = requests.get('http://localhost:4040/api/tunnels', timeout=2)
        if response.status_code == 200:
            data = response.json()
            if data.get('tunnels'):
                tunnel = data['tunnels'][0]
                public_url = tunnel['public_url']
                print(f"   ✅ Tunnel is active")
                print(f"   URL: {public_url}/webhook/jira")
            else:
                print("   ❌ No tunnels found")
        else:
            print("   ⚠️  ngrok not responding")
    except:
        print("   ❌ ngrok is not running")
        print("   Start with: ngrok http 5000")
    
    # 3. Jira Connection
    print("\n🎫 Jira Connection:")
    try:
        jira = JIRA(
            server=os.getenv('JIRA_SERVER'),
            basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
        )
        print(f"   ✅ Connected to {os.getenv('JIRA_SERVER')}")
    except Exception as e:
        print(f"   ❌ Failed to connect: {str(e)}")
        return
    
    # 4. Recent Activity
    print("\n📊 Recent Remediation Activity (Last 10 minutes):")
    print("   " + "-"*66)
    
    activity = get_recent_comments(jira, minutes=10)
    
    if activity:
        for item in activity:
            status_icon = "✅" if "✅" in item['comment'] else "⚠️" if "⚠️" in item['comment'] else "📝"
            print(f"\n   {status_icon} {item['ticket']}: {item['title']}")
            print(f"      Status: {item['status']}")
            print(f"      Time: {item['time']}")
            print(f"      Result: {item['comment']}")
    else:
        print("   No recent remediation activity found")
        print("   Tip: Change a ticket status to 'In Progress' to trigger remediation")
    
    print("\n" + "="*70)
    print("💡 How to See Remediation in Progress:")
    print("="*70)
    print("""
   1. Terminal Logs (Real-time):
      tail -f server.log | grep -E "Processing|Remediation|Successfully"
   
   2. Better Monitor (Colored output):
      ./monitor_remediation.sh
   
   3. Check Specific Ticket:
      python check_ticket.py TICKET-KEY
   
   4. Watch for These Signs:
      🎯 "Processing ticket: TICKET-KEY"
      🔍 "Analyzing with OpenAI..."
      ⚙️  "Remediating S3 bucket..."
      ✅ "Successfully blocked public access"
      💬 "Adding comment to Jira..."
   
   5. In Jira Ticket:
      • Watch for automated comments appearing
      • Comments appear within 10-15 seconds
      • Look for ✅ (success) or ❌ (failure) emoji
   
   6. Check Webhook Deliveries in Jira:
      • Settings → System → WebHooks
      • Click your webhook
      • View "Recent Deliveries"
      • Status 200 = Success
""")
    
    print("="*70 + "\n")

if __name__ == '__main__':
    main()

