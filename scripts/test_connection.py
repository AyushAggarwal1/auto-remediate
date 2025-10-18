#!/usr/bin/env python3
"""
Quick Connection Test Script
Tests Jira, AWS, and OpenAI connections
"""

import os
from dotenv import load_dotenv

load_dotenv()

print("="*60)
print("Testing Connections")
print("="*60)

# Test Jira
print("\n1. Testing Jira Connection...")
try:
    from jira import JIRA
    jira = JIRA(
        server=os.getenv('JIRA_SERVER'),
        basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
    )
    projects = jira.projects()
    print(f"   ✅ Connected to Jira: {os.getenv('JIRA_SERVER')}")
    print(f"   Found {len(projects)} projects:")
    for p in projects[:5]:
        print(f"      - {p.key}: {p.name}")
except Exception as e:
    print(f"   ❌ Jira connection failed: {str(e)}")

# Test AWS
print("\n2. Testing AWS Connection...")
try:
    import boto3
    s3 = boto3.client('s3')
    buckets = s3.list_buckets()
    print(f"   ✅ Connected to AWS")
    print(f"   Found {len(buckets['Buckets'])} S3 buckets:")
    for b in buckets['Buckets'][:5]:
        print(f"      - {b['Name']}")
except Exception as e:
    print(f"   ❌ AWS connection failed: {str(e)}")

# Test OpenAI
print("\n3. Testing OpenAI Connection...")
openai_key = os.getenv('OPENAI_API_KEY')
if openai_key and openai_key != 'your_openai_api_key':
    try:
        from openai import OpenAI
        client = OpenAI(api_key=openai_key)
        # Simple test
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Say 'connection test successful'"}],
            max_tokens=10
        )
        print(f"   ✅ Connected to OpenAI")
        print(f"   Response: {response.choices[0].message.content}")
    except Exception as e:
        print(f"   ❌ OpenAI connection failed: {str(e)}")
else:
    print(f"   ⚠️  OpenAI API key not configured")

# Test GitHub (optional)
print("\n4. Testing GitHub Connection...")
github_token = os.getenv('GITHUB_TOKEN')
if github_token and github_token != 'your_github_personal_access_token':
    try:
        from github import Github
        g = Github(github_token)
        user = g.get_user()
        print(f"   ✅ Connected to GitHub")
        print(f"   User: {user.login}")
        print(f"   Repos: {user.public_repos}")
    except Exception as e:
        print(f"   ❌ GitHub connection failed: {str(e)}")
else:
    print(f"   ⚠️  GitHub token not configured (optional)")

print("\n" + "="*60)
print("Connection Test Complete!")
print("="*60)

# Summary
print("\n📋 Quick Actions:")
print("   • Start server: python main.py")
print("   • Manual test: curl -X POST http://localhost:5000/manual/remediate/TICKET-KEY")
print("   • Health check: curl http://localhost:5000/health")
print("\n📖 Read TEST_REAL.md for complete testing guide")

