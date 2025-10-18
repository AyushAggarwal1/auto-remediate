"""
GitHub Integration for creating PRs with bug fixes
"""
import logging
import os
from github import Github, GithubException
from remediation.openai_analyzer import OpenAIAnalyzer

logger = logging.getLogger(__name__)


class GitHubHandler:
    """Handles GitHub operations for code bug remediation"""
    
    def __init__(self, token):
        self.github = Github(token)
        self.openai_analyzer = OpenAIAnalyzer(api_key=os.getenv('OPENAI_API_KEY'))
    
    def _parse_repository(self, repo_input):
        """
        Parse repository string to extract owner/repo format
        
        Args:
            repo_input: Can be:
                - "owner/repo" (already correct format)
                - "https://github.com/owner/repo" (full URL)
                - "https://github.com/owner/repo.git" (git URL)
        
        Returns:
            str: Repository in "owner/repo" format
        """
        if not repo_input:
            return None
        
        # Remove trailing slashes, .git, etc.
        repo_input = repo_input.rstrip('/').rstrip('.git')
        
        # If it's a URL, extract the owner/repo part
        if 'github.com' in repo_input:
            # Extract path after github.com/
            parts = repo_input.split('github.com/')
            if len(parts) > 1:
                path = parts[1]
                # Remove any query parameters or fragments
                path = path.split('?')[0].split('#')[0]
                return path
        
        # If it's already in owner/repo format, return as is
        if '/' in repo_input and not repo_input.startswith('http'):
            return repo_input
        
        # Return as is and let GitHub API handle any errors
        return repo_input
    
    def create_fix_pr(self, analysis, title, description):
        """
        Create a Pull Request with bug fix
        
        Args:
            analysis: OpenAI analysis result
            title: Original issue title
            description: Original issue description
            
        Returns:
            dict: PR creation result
        """
        try:
            details = analysis.get('details', {})
            repository = details.get('repository')
            file_path = details.get('file_path')
            fix_description = details.get('fix_description', '')
            
            if not repository:
                return {
                    'success': False,
                    'error': 'Repository name not found in analysis. Please specify repository in the ticket.'
                }
            
            # Parse repository to extract owner/repo format
            parsed_repo = self._parse_repository(repository)
            logger.info(f"Creating PR for repository: {repository} (parsed: {parsed_repo})")
            
            # Get repository
            try:
                repo = self.github.get_repo(parsed_repo)
            except GithubException as e:
                return {
                    'success': False,
                    'error': f'Failed to access repository {repository}: {str(e)}'
                }
            
            # Get default branch
            default_branch = repo.default_branch
            base_branch = repo.get_branch(default_branch)
            
            # Create new branch with unique name
            import time
            timestamp = int(time.time())
            base_branch_name = title.lower().replace(' ', '-')[:40]  # Shorter to make room for timestamp
            branch_name = f"auto-fix/{base_branch_name}-{timestamp}"
            
            try:
                repo.create_git_ref(
                    ref=f"refs/heads/{branch_name}",
                    sha=base_branch.commit.sha
                )
                logger.info(f"Created branch: {branch_name}")
            except GithubException as e:
                if e.status == 422:  # Branch already exists (very unlikely with timestamp)
                    # Add random suffix as last resort
                    import random
                    random_suffix = random.randint(1000, 9999)
                    branch_name = f"{branch_name}-{random_suffix}"
                    repo.create_git_ref(
                        ref=f"refs/heads/{branch_name}",
                        sha=base_branch.commit.sha
                    )
                    logger.info(f"Created branch with random suffix: {branch_name}")
                else:
                    raise
            
            # Get current file content if file path is specified
            changes_made = []
            if file_path:
                result = self._fix_specific_file(repo, branch_name, file_path, title, description)
                changes_made.append(result)
            else:
                # If no specific file, create a documentation or config change
                result = self._create_generic_fix(repo, branch_name, title, description, fix_description)
                changes_made.append(result)
            
            # Create Pull Request
            pr_title = f"[AUTO-FIX] {title}"
            pr_body = f"""## Automated Bug Fix

**Original Issue:** {title}

**Description:**
{description}

**Solution:**
{analysis.get('solution', 'Automated fix applied')}

**Changes Made:**
{chr(10).join(f'- {change}' for change in changes_made)}

**Fix Details:**
{fix_description}

---
*This PR was automatically generated by the Auto-Remediation System*
"""
            
            pr = repo.create_pull(
                title=pr_title,
                body=pr_body,
                head=branch_name,
                base=default_branch
            )
            
            logger.info(f"Created PR: {pr.html_url}")
            
            return {
                'success': True,
                'message': f'✅ Created Pull Request: {pr.html_url}',
                'pr_url': pr.html_url,
                'pr_number': pr.number,
                'branch': branch_name
            }
            
        except Exception as e:
            logger.error(f"GitHub PR creation error: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': f'Failed to create PR: {str(e)}'
            }
    
    def _fix_specific_file(self, repo, branch_name, file_path, title, description):
        """Fix a specific file in the repository"""
        try:
            # Get current file content
            file_content = repo.get_contents(file_path, ref=branch_name)
            current_code = file_content.decoded_content.decode('utf-8')
            
            # Generate fix using OpenAI
            logger.info(f"Generating fix for {file_path}")
            fix_result = self.openai_analyzer.generate_code_fix(
                title=title,
                description=description,
                code_context=current_code
            )
            
            fixed_code = fix_result.get('fixed_code', current_code)
            explanation = fix_result.get('explanation', 'Applied automated fix')
            
            # Update file
            repo.update_file(
                path=file_path,
                message=f"Fix: {title}\n\n{explanation}",
                content=fixed_code,
                sha=file_content.sha,
                branch=branch_name
            )
            
            logger.info(f"Updated file: {file_path}")
            return f"Fixed `{file_path}`: {explanation}"
            
        except Exception as e:
            logger.error(f"Failed to fix file {file_path}: {str(e)}")
            # If file doesn't exist or can't be fixed, create a new fix file
            return self._create_fix_documentation(repo, branch_name, file_path, title, description)
    
    def _create_fix_documentation(self, repo, branch_name, file_path, title, description):
        """Create a documentation file with fix instructions if direct fix fails"""
        try:
            fix_doc_path = "AUTOMATED_FIX_INSTRUCTIONS.md"
            fix_content = f"""# Automated Fix Instructions

## Issue: {title}

**File:** `{file_path}`

**Description:**
{description}

## Recommended Fix
Please review the following recommendations and apply the fix manually:

1. Review the code in `{file_path}`
2. Apply the necessary changes as described in the issue
3. Run tests to verify the fix
4. Update this PR with the actual code changes

---
*This file was created because the automated fix could not be directly applied.*
"""
            
            try:
                # Check if file exists
                existing_file = repo.get_contents(fix_doc_path, ref=branch_name)
                repo.update_file(
                    path=fix_doc_path,
                    message=f"Update fix instructions: {title}",
                    content=fix_content,
                    sha=existing_file.sha,
                    branch=branch_name
                )
            except:
                # Create new file
                repo.create_file(
                    path=fix_doc_path,
                    message=f"Add fix instructions: {title}",
                    content=fix_content,
                    branch=branch_name
                )
            
            return f"Created fix instructions document: `{fix_doc_path}`"
            
        except Exception as e:
            logger.error(f"Failed to create fix documentation: {str(e)}")
            return f"Unable to create fix for `{file_path}`: {str(e)}"
    
    def _create_generic_fix(self, repo, branch_name, title, description, fix_description):
        """Create a generic fix when no specific file is mentioned"""
        try:
            # Create a fix documentation file
            fix_file_path = f"fixes/{title.lower().replace(' ', '_')[:50]}.md"
            fix_content = f"""# Bug Fix: {title}

## Description
{description}

## Solution
{fix_description}

## Implementation Notes
This automated fix was created based on the issue description. Please review and implement the necessary changes in your codebase.

## Steps to Complete
1. Review the solution above
2. Identify the affected files
3. Implement the fix
4. Add tests to prevent regression
5. Update this PR with actual code changes

---
*Generated by Auto-Remediation System*
"""
            
            repo.create_file(
                path=fix_file_path,
                message=f"Add fix documentation: {title}",
                content=fix_content,
                branch=branch_name
            )
            
            return f"Created fix documentation: `{fix_file_path}`"
            
        except Exception as e:
            logger.error(f"Failed to create generic fix: {str(e)}")
            # Last resort - create README update
            try:
                readme_path = "PENDING_FIXES.md"
                readme_content = f"""# Pending Fix

**Issue:** {title}

**Details:** {description}

**Recommended Action:** {fix_description}
"""
                repo.create_file(
                    path=readme_path,
                    message=f"Document pending fix: {title}",
                    content=readme_content,
                    branch=branch_name
                )
                return f"Created pending fix document: `{readme_path}`"
            except Exception as e2:
                logger.error(f"Failed to create any documentation: {str(e2)}")
                raise Exception(f"Unable to create fix: {str(e)}")

