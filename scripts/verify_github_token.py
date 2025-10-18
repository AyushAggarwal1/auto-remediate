#!/usr/bin/env python3
"""
Verify GitHub Token Permissions
Tests if the current GitHub token has the necessary permissions for PR creation
"""

from github import Github
import os
from dotenv import load_dotenv

def main():
    load_dotenv()
    token = os.getenv('GITHUB_TOKEN')
    
    print("=" * 70)
    print("GitHub Token Verification")
    print("=" * 70)
    print()
    
    if not token:
        print("❌ No GitHub token found in .env file")
        print()
        print("To fix:")
        print("  1. Create/get a GitHub Personal Access Token")
        print("  2. Add it to .env: GITHUB_TOKEN=your_token_here")
        print()
        print("See: FIX_GITHUB_PERMISSIONS.md for detailed instructions")
        return False
    
    print(f"🔑 Token found: {token[:10]}...{token[-4:]}")
    print()
    
    try:
        g = Github(token)
        user = g.get_user()
        print(f"✅ Authenticated as: {user.login}")
        print(f"   Name: {user.name or 'Not set'}")
        print(f"   Email: {user.email or 'Not public'}")
        print()
        
        # Test repository access
        test_repo = "accuknox/cspm-backend"
        print(f"Testing access to: {test_repo}")
        print("-" * 70)
        
        try:
            repo = g.get_repo(test_repo)
            print(f"✅ Can access repository: {repo.full_name}")
            print(f"   Description: {repo.description or 'No description'}")
            print(f"   Private: {repo.private}")
            print(f"   Default branch: {repo.default_branch}")
            print()
            
            # Check permissions
            perms = repo.permissions
            print("Repository Permissions:")
            print(f"  - Admin:  {perms.admin} {'✅' if perms.admin else ''}")
            print(f"  - Push:   {perms.push} {'✅ CAN CREATE BRANCHES/PRS' if perms.push else '❌ CANNOT CREATE BRANCHES/PRS'}")
            print(f"  - Pull:   {perms.pull} {'✅' if perms.pull else ''}")
            print()
            
            if perms.push:
                print("✅ SUCCESS! Token has correct permissions")
                print()
                print("You can now:")
                print("  - Create branches")
                print("  - Commit changes")
                print("  - Create Pull Requests")
                print()
                print("🚀 Ready to create PRs automatically!")
                return True
            else:
                print("❌ INSUFFICIENT PERMISSIONS")
                print()
                print("Your token CANNOT create branches or PRs.")
                print()
                print("To fix:")
                print("  1. Go to: https://github.com/settings/tokens")
                print("  2. Generate new token with 'repo' scope")
                print("  3. Update .env file: GITHUB_TOKEN=new_token")
                print("  4. Restart the server")
                print()
                print("See: FIX_GITHUB_PERMISSIONS.md for detailed guide")
                return False
                
        except Exception as e:
            print(f"❌ Cannot access repository: {test_repo}")
            print(f"   Error: {e}")
            print()
            print("Possible reasons:")
            print("  1. Repository is private and token doesn't have 'repo' scope")
            print("  2. Token doesn't have access to this specific repository")
            print("  3. Repository name is incorrect")
            print()
            print("To fix:")
            print("  1. Generate token with 'repo' scope (for private repos)")
            print("  2. OR use fine-grained token with access to this repo")
            print()
            print("See: FIX_GITHUB_PERMISSIONS.md for detailed guide")
            return False
        
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        print()
        print("Possible reasons:")
        print("  1. Token is invalid")
        print("  2. Token has expired")
        print("  3. Token format is incorrect")
        print()
        print("To fix:")
        print("  1. Generate a new token: https://github.com/settings/tokens")
        print("  2. Copy the entire token (including 'github_pat_' prefix)")
        print("  3. Update .env: GITHUB_TOKEN=your_new_token")
        print()
        print("See: FIX_GITHUB_PERMISSIONS.md for detailed guide")
        return False

if __name__ == "__main__":
    print()
    success = main()
    print()
    print("=" * 70)
    if success:
        print("✅ All checks passed!")
    else:
        print("❌ Fix the issues above and try again")
    print("=" * 70)
    print()

