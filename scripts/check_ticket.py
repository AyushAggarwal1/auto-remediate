#!/usr/bin/env python3
"""
Quick script to check a Jira ticket's details and comments
"""
import os
import sys
from jira import JIRA
from dotenv import load_dotenv

load_dotenv()

if len(sys.argv) < 2:
    print("Usage: python check_ticket.py TICKET-KEY")
    sys.exit(1)

ticket_key = sys.argv[1]

print(f"\n{'='*60}")
print(f"Checking Jira Ticket: {ticket_key}")
print('='*60)

try:
    jira = JIRA(
        server=os.getenv('JIRA_SERVER'),
        basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
    )
    
    issue = jira.issue(ticket_key)
    
    print(f"\n📋 Ticket Details:")
    print(f"   Title: {issue.fields.summary}")
    print(f"   Status: {issue.fields.status}")
    print(f"   Type: {issue.fields.issuetype}")
    print(f"   Description:")
    desc = issue.fields.description or "(No description)"
    for line in desc.split('\n')[:10]:
        print(f"      {line}")
    
    print(f"\n💬 Comments ({len(issue.fields.comment.comments)}):")
    for i, comment in enumerate(issue.fields.comment.comments[-5:], 1):
        print(f"\n   Comment {i} by {comment.author}:")
        print(f"   {comment.created}")
        for line in comment.body.split('\n')[:5]:
            print(f"      {line}")
        if len(comment.body.split('\n')) > 5:
            print(f"      ... (truncated)")
    
    print(f"\n{'='*60}")
    print(f"Ticket URL: {os.getenv('JIRA_SERVER')}/browse/{ticket_key}")
    print('='*60 + "\n")

except Exception as e:
    print(f"❌ Error: {str(e)}")
    sys.exit(1)

