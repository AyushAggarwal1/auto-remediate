#!/usr/bin/env python3
"""
Manual Testing Script for Auto-Remediation System

This script allows you to test the remediation system without 
setting up Jira webhooks.
"""

import os
import sys
from dotenv import load_dotenv
from remediation.openai_analyzer import OpenAIAnalyzer
from remediation.aws_handler import AWSHandler
from remediation.github_handler import GitHubHandler

load_dotenv()


def test_s3_remediation():
    """Test S3 bucket remediation"""
    print("\n" + "="*60)
    print("Testing S3 Bucket Remediation")
    print("="*60 + "\n")
    
    # Sample ticket
    title = "Public S3 Bucket - test-public-bucket"
    description = """
    S3 bucket "test-public-bucket" is publicly accessible.
    This is a security risk and needs immediate remediation.
    Action required: Make the bucket private and block all public access.
    """
    
    print(f"Title: {title}")
    print(f"Description: {description}\n")
    
    # Analyze with OpenAI
    print("Step 1: Analyzing with OpenAI...")
    analyzer = OpenAIAnalyzer(api_key=os.getenv('OPENAI_API_KEY'))
    analysis = analyzer.analyze_issue(title, description)
    
    print(f"  Type: {analysis.get('type')}")
    print(f"  Solution: {analysis.get('solution')}")
    print(f"  Details: {analysis.get('details')}\n")
    
    # Execute remediation
    if analysis.get('type') == 'aws_s3_security':
        print("Step 2: Executing S3 remediation...")
        aws_handler = AWSHandler()
        result = aws_handler.remediate_s3_bucket(analysis)
        
        print(f"  Success: {result.get('success')}")
        print(f"  Message: {result.get('message')}")
        if not result.get('success'):
            print(f"  Error: {result.get('error')}")
    else:
        print("  Skipping: Not an S3 security issue")


def test_code_bug_remediation():
    """Test code bug remediation"""
    print("\n" + "="*60)
    print("Testing Code Bug Remediation")
    print("="*60 + "\n")
    
    # Sample ticket
    title = "SQL Injection vulnerability in user login"
    description = """
    The login endpoint is vulnerable to SQL injection attacks.
    
    Repository: owner/repository-name
    File: src/auth/login.py
    
    The SQL query is directly concatenating user input without 
    proper parameterization. This needs to be fixed using 
    parameterized queries.
    """
    
    print(f"Title: {title}")
    print(f"Description: {description}\n")
    
    # Analyze with OpenAI
    print("Step 1: Analyzing with OpenAI...")
    analyzer = OpenAIAnalyzer(api_key=os.getenv('OPENAI_API_KEY'))
    analysis = analyzer.analyze_issue(title, description)
    
    print(f"  Type: {analysis.get('type')}")
    print(f"  Solution: {analysis.get('solution')}")
    print(f"  Details: {analysis.get('details')}\n")
    
    # Execute remediation
    if analysis.get('type') == 'code_bug':
        print("Step 2: Creating GitHub PR...")
        github_token = os.getenv('GITHUB_TOKEN')
        if not github_token:
            print("  Skipping: GITHUB_TOKEN not configured")
            return
            
        github_handler = GitHubHandler(token=github_token)
        result = github_handler.create_fix_pr(analysis, title, description)
        
        print(f"  Success: {result.get('success')}")
        if result.get('success'):
            print(f"  PR URL: {result.get('pr_url')}")
            print(f"  Branch: {result.get('branch')}")
        else:
            print(f"  Error: {result.get('error')}")
    else:
        print("  Skipping: Not a code bug issue")


def test_openai_only():
    """Test only OpenAI analysis without executing remediation"""
    print("\n" + "="*60)
    print("Testing OpenAI Analysis Only")
    print("="*60 + "\n")
    
    test_cases = [
        {
            "title": "Public S3 bucket detected",
            "description": "S3 bucket my-data-bucket is publicly accessible"
        },
        {
            "title": "Fix memory leak in API server",
            "description": "Memory leak in src/api/server.go. Repository: company/backend-api"
        },
        {
            "title": "Enable S3 encryption",
            "description": "Enable default encryption for bucket secure-data-bucket"
        }
    ]
    
    analyzer = OpenAIAnalyzer(api_key=os.getenv('OPENAI_API_KEY'))
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest Case {i}:")
        print(f"  Title: {test_case['title']}")
        print(f"  Description: {test_case['description']}")
        
        analysis = analyzer.analyze_issue(
            test_case['title'],
            test_case['description']
        )
        
        print(f"  Result:")
        print(f"    Type: {analysis.get('type')}")
        print(f"    Solution: {analysis.get('solution')}")
        print(f"    Details: {analysis.get('details')}")


def main():
    """Main test menu"""
    print("\n" + "="*60)
    print("Auto-Remediation System - Manual Testing")
    print("="*60)
    
    # Check OpenAI API key
    if not os.getenv('OPENAI_API_KEY'):
        print("\nERROR: OPENAI_API_KEY not configured in .env file")
        sys.exit(1)
    
    print("\nSelect a test to run:")
    print("1. Test S3 Bucket Remediation")
    print("2. Test Code Bug Remediation (GitHub PR)")
    print("3. Test OpenAI Analysis Only")
    print("4. Run All Tests")
    print("0. Exit")
    
    choice = input("\nEnter your choice (0-4): ").strip()
    
    if choice == '1':
        test_s3_remediation()
    elif choice == '2':
        test_code_bug_remediation()
    elif choice == '3':
        test_openai_only()
    elif choice == '4':
        test_openai_only()
        test_s3_remediation()
        test_code_bug_remediation()
    elif choice == '0':
        print("Exiting...")
        sys.exit(0)
    else:
        print("Invalid choice!")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("Test completed!")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()

