"""
OpenAI Integration for analyzing Jira tickets and generating solutions
"""
import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)


class OpenAIAnalyzer:
    """Analyzes issues using OpenAI and determines remediation strategy"""
    
    def __init__(self, api_key):
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4o"
    
    def analyze_issue(self, title, description):
        """
        Analyze a Jira ticket and determine the remediation approach
        
        Args:
            title: Ticket title/summary
            description: Ticket description
            
        Returns:
            dict: Analysis result with type, solution, and action details
        """
        try:
            prompt = self._build_analysis_prompt(title, description)
            
            system_prompt = """You are an expert DevOps and security automation assistant. 
Analyze the given issue and provide a structured remediation plan.

Supported remediation types:
1. aws_s3_security - S3 bucket security issues (public access, encryption, etc.)
2. code_bug - Code bugs that need PR fixes
3. aws_iam_security - IAM policy issues
4. manual - Issues that require manual intervention

Always respond with valid JSON in this format:
{
    "type": "aws_s3_security|code_bug|aws_iam_security|manual",
    "solution": "Brief description of the solution",
    "details": {
        // Type-specific details
    }
}"""
            
            # Log the full prompt being sent
            logger.info("=" * 80)
            logger.info("GPT PROMPT - SYSTEM:")
            logger.info(system_prompt)
            logger.info("-" * 80)
            logger.info("GPT PROMPT - USER:")
            logger.info(prompt)
            logger.info("=" * 80)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Log the full response
            logger.info("=" * 80)
            logger.info("GPT RESPONSE:")
            logger.info(json.dumps(result, indent=2))
            logger.info("=" * 80)
            
            return result
            
        except Exception as e:
            logger.error(f"OpenAI analysis error: {str(e)}", exc_info=True)
            return {
                'type': 'manual',
                'solution': f'Error analyzing issue: {str(e)}',
                'details': {}
            }
    
    def _build_analysis_prompt(self, title, description):
        """Build the prompt for OpenAI analysis"""
        return f"""Analyze this issue and provide a remediation plan:

Title: {title}

Description:
{description}

Determine:
1. What type of issue is this?
2. What's the best automated solution?
3. What specific actions need to be taken?

For AWS S3 security issues, include:
- bucket_name (extracted from title/description)
- action (e.g., "make_private", "enable_encryption", "block_public_access")

For code bugs, include:
- repository (if mentioned)
- file_path (if mentioned)
- fix_description (what needs to be fixed)
- suggested_code (if applicable)

Provide your response as JSON."""
    
    def generate_code_fix(self, title, description, code_context=""):
        """
        Generate a code fix for a bug
        
        Args:
            title: Bug title
            description: Bug description
            code_context: Existing code to fix
            
        Returns:
            dict: Fixed code and explanation
        """
        try:
            system_prompt = "You are an expert software engineer. Provide clear, secure, and efficient code fixes."
            
            prompt = f"""Fix the following code issue:

Title: {title}
Description: {description}

Current Code:
{code_context if code_context else "No code context provided"}

Provide:
1. Fixed code
2. Explanation of the fix
3. Test suggestions

Respond in JSON format:
{{
    "fixed_code": "...",
    "explanation": "...",
    "test_suggestions": "..."
}}"""

            # Log the full prompt
            logger.info("=" * 80)
            logger.info("GPT CODE FIX PROMPT - SYSTEM:")
            logger.info(system_prompt)
            logger.info("-" * 80)
            logger.info("GPT CODE FIX PROMPT - USER:")
            logger.info(prompt)
            logger.info("=" * 80)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Log the response
            logger.info("=" * 80)
            logger.info("GPT CODE FIX RESPONSE:")
            logger.info(json.dumps(result, indent=2))
            logger.info("=" * 80)
            
            return result
            
        except Exception as e:
            logger.error(f"Code fix generation error: {str(e)}", exc_info=True)
            return {
                'fixed_code': '',
                'explanation': f'Error generating fix: {str(e)}',
                'test_suggestions': ''
            }

