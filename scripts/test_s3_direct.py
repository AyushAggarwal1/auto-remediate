#!/usr/bin/env python3
"""
Direct S3 Remediation Test (Bypasses OpenAI)
Tests S3 bucket remediation without needing OpenAI API key
"""

import os
import sys
from dotenv import load_dotenv
from remediation.aws_handler import AWSHandler
from jira import JIRA

load_dotenv()

if len(sys.argv) < 3:
    print("Usage: python test_s3_direct.py TICKET-KEY BUCKET-NAME")
    print("Example: python test_s3_direct.py JIRATEST-1765720 sourabh-testing-bucket")
    sys.exit(1)

ticket_key = sys.argv[1]
bucket_name = sys.argv[2]

print(f"\n{'='*60}")
print(f"Direct S3 Remediation Test")
print('='*60)
print(f"Ticket: {ticket_key}")
print(f"Bucket: {bucket_name}")
print('='*60 + "\n")

# Connect to Jira
print("1. Connecting to Jira...")
try:
    jira = JIRA(
        server=os.getenv('JIRA_SERVER'),
        basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
    )
    issue = jira.issue(ticket_key)
    print(f"   ✅ Connected. Ticket: {issue.fields.summary}")
except Exception as e:
    print(f"   ❌ Failed: {str(e)}")
    sys.exit(1)

# Add starting comment
print("\n2. Adding comment to Jira...")
try:
    jira.add_comment(issue, "🧪 Direct S3 remediation test started (bypassing OpenAI)...")
    print("   ✅ Comment added")
except Exception as e:
    print(f"   ⚠️  Warning: {str(e)}")

# Prepare analysis (simulating OpenAI response)
print("\n3. Preparing remediation (skipping OpenAI)...")
analysis = {
    'type': 'aws_s3_security',
    'solution': 'Block public access and set bucket to private',
    'details': {
        'bucket_name': bucket_name,
        'action': 'make_private'
    }
}
print(f"   ✅ Analysis ready:")
print(f"      Type: {analysis['type']}")
print(f"      Bucket: {analysis['details']['bucket_name']}")
print(f"      Action: {analysis['details']['action']}")

# Execute S3 remediation
print("\n4. Executing S3 remediation...")
try:
    aws_handler = AWSHandler()
    result = aws_handler.remediate_s3_bucket(analysis)
    
    print(f"\n   Result:")
    print(f"   Success: {result.get('success')}")
    print(f"   Message:\n{result.get('message', result.get('error'))}")
    
    # Add result to Jira
    print("\n5. Updating Jira ticket...")
    if result.get('success'):
        comment = f"✅ Direct S3 Remediation Test - SUCCESS\n\n{result.get('message')}"
        jira.add_comment(issue, comment)
        print("   ✅ Success comment added to Jira")
    else:
        comment = f"❌ Direct S3 Remediation Test - FAILED\n\nError: {result.get('error')}"
        jira.add_comment(issue, comment)
        print("   ❌ Failure comment added to Jira")
    
except Exception as e:
    print(f"   ❌ Remediation failed: {str(e)}")
    try:
        jira.add_comment(issue, f"❌ Direct S3 remediation test failed: {str(e)}")
    except:
        pass
    sys.exit(1)

print(f"\n{'='*60}")
print("Test Complete!")
print(f"View ticket: {os.getenv('JIRA_SERVER')}/browse/{ticket_key}")
print('='*60 + "\n")

# Check bucket status
print("6. Verifying bucket settings...")
try:
    import boto3
    s3_client = boto3.client('s3')
    
    # Check public access block
    try:
        pab = s3_client.get_public_access_block(Bucket=bucket_name)
        config = pab['PublicAccessBlockConfiguration']
        print("\n   Public Access Block Status:")
        print(f"   - BlockPublicAcls: {config.get('BlockPublicAcls', False)}")
        print(f"   - IgnorePublicAcls: {config.get('IgnorePublicAcls', False)}")
        print(f"   - BlockPublicPolicy: {config.get('BlockPublicPolicy', False)}")
        print(f"   - RestrictPublicBuckets: {config.get('RestrictPublicBuckets', False)}")
    except Exception as e:
        print(f"   ⚠️  Could not check public access block: {str(e)}")
    
    # Check ACL
    try:
        acl = s3_client.get_bucket_acl(Bucket=bucket_name)
        print(f"\n   Bucket ACL:")
        for grant in acl['Grants']:
            grantee = grant['Grantee']
            permission = grant['Permission']
            if grantee['Type'] == 'Group':
                print(f"   - {grantee.get('URI', 'Unknown')}: {permission}")
            else:
                print(f"   - {grantee.get('DisplayName', 'Owner')}: {permission}")
    except Exception as e:
        print(f"   ⚠️  Could not check ACL: {str(e)}")
        
except Exception as e:
    print(f"   ⚠️  Could not verify: {str(e)}")

print()

