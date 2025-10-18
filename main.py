"""
Auto Remediation System
Monitors Jira tickets and automatically fixes issues using OpenAI
"""
import os
import logging
import json
from flask import Flask, request, jsonify
from jira import JIRA
from dotenv import load_dotenv
from remediation.openai_analyzer import OpenAIAnalyzer
from remediation.aws_handler import AWSHandler
from remediation.github_handler import GitHubHandler

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Initialize components
openai_analyzer = OpenAIAnalyzer(api_key=os.getenv('OPENAI_API_KEY'))
aws_handler = AWSHandler()

# GitHub handler is optional (only needed for code bug fixes)
github_token = os.getenv('GITHUB_TOKEN')
github_handler = GitHubHandler(token=github_token) if github_token else None

# Initialize Jira client
jira_client = JIRA(
    server=os.getenv('JIRA_SERVER'),
    basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
)


def process_remediation_ticket(ticket_key):
    """
    Process a Jira ticket marked for remediation
    
    Args:
        ticket_key: Jira ticket key (e.g., PROJ-123)
    """
    try:
        # Fetch ticket details
        logger.info(f"Processing ticket: {ticket_key}")
        issue = jira_client.issue(ticket_key)
        
        title = issue.fields.summary
        description = issue.fields.description or "No description provided"
        
        logger.info(f"Title: {title}")
        logger.info(f"Description: {description}")
        
        # Add comment to ticket
        jira_client.add_comment(issue, "Auto-remediation process started...")
        
        # Analyze with OpenAI
        logger.info("Analyzing issue with OpenAI...")
        analysis = openai_analyzer.analyze_issue(title, description)
        
        remediation_type = analysis.get('type')
        solution = analysis.get('solution')
        details = analysis.get('details', {})
        
        logger.info(f"Remediation type: {remediation_type}")
        logger.info(f"Solution: {solution}")
        
        # Add AI analysis as comment to Jira (so team can see what GPT thinks)
        ai_comment = f"""🤖 **AI Analysis Complete**

**Issue Type:** {remediation_type}

**Recommended Solution:**
{solution}

**Analysis Details:**
```json
{json.dumps(details, indent=2)}
```

---
*Proceeding with automated remediation...*"""
        
        jira_client.add_comment(issue, ai_comment)
        logger.info("AI analysis added to Jira ticket")
        
        # Execute remediation based on type
        result = None
        if remediation_type == 'aws_s3_security':
            result = aws_handler.remediate_s3_bucket(analysis)
        elif remediation_type == 'code_bug':
            if github_handler:
                result = github_handler.create_fix_pr(analysis, title, description)
            else:
                logger.warning("GitHub handler not initialized (token not configured)")
                jira_client.add_comment(
                    issue,
                    "⚠️ Cannot create PR: GitHub token not configured. Please add GITHUB_TOKEN to .env file."
                )
                return
        else:
            logger.warning(f"Manual remediation required: {remediation_type}")
            
            # For manual items, provide detailed guidance
            manual_comment = f"""⚠️ **Manual Intervention Required**

This issue has been analyzed but requires manual remediation.

**Why Manual?**
- The issue is too complex for automated remediation
- Requires human judgment or approval
- Involves multiple systems or manual verification
- No automated handler available for this type

**What You Can Do:**
"""
            
            # Add steps if provided by GPT
            if 'steps' in details:
                manual_comment += "\n**Recommended Steps:**\n"
                for i, step in enumerate(details['steps'], 1):
                    manual_comment += f"{i}. {step}\n"
            elif 'actions' in details:
                manual_comment += "\n**Recommended Actions:**\n"
                for i, action in enumerate(details['actions'], 1):
                    manual_comment += f"{i}. {action}\n"
            else:
                manual_comment += "\nReview the AI analysis above and take appropriate action based on your team's procedures."
            
            jira_client.add_comment(issue, manual_comment)
            return
        
        # Update ticket with result
        if result and result.get('success'):
            comment = f"✅ Auto-remediation completed successfully!\n\n{result.get('message', '')}"
            jira_client.add_comment(issue, comment)
            
            # Optionally transition ticket to resolved
            # jira_client.transition_issue(issue, 'Done')
        else:
            error_msg = result.get('error', 'Unknown error') if result else 'No result returned'
            comment = f"❌ Auto-remediation failed: {error_msg}"
            jira_client.add_comment(issue, comment)
            
    except Exception as e:
        logger.error(f"Error processing ticket {ticket_key}: {str(e)}", exc_info=True)
        try:
            jira_client.add_comment(
                ticket_key,
                f"❌ Auto-remediation error: {str(e)}"
            )
        except:
            pass


@app.route('/webhook/jira', methods=['POST'])
def jira_webhook():
    """
    Webhook endpoint for Jira issue updates
    Configure this in Jira: Project Settings > Webhooks
    """
    try:
        data = request.json
        
        # Check if this is an issue update event
        webhook_event = data.get('webhookEvent')
        if webhook_event != 'jira:issue_updated':
            return jsonify({'status': 'ignored', 'reason': 'not an issue update'}), 200
        
        # Get issue details
        issue = data.get('issue', {})
        issue_key = issue.get('key')
        
        # Check if status changed to "remediate"
        changelog = data.get('changelog', {})
        items = changelog.get('items', [])
        
        for item in items:
            # Check if status changed to one of our trigger statuses
            new_status = item.get('toString', '').lower()
            trigger_statuses = ['remediate', 'in progress']  # Add more statuses as needed
            
            if item.get('field') == 'status' and new_status in trigger_statuses:
                logger.info(f"Ticket {issue_key} status changed to '{new_status}' - triggering remediation")
                
                # Process asynchronously (in production, use Celery or similar)
                process_remediation_ticket(issue_key)
                
                return jsonify({
                    'status': 'success',
                    'message': f'Processing remediation for {issue_key} (status: {new_status})'
                }), 200
        
        return jsonify({'status': 'ignored', 'reason': 'status not set to remediate'}), 200
        
    except Exception as e:
        logger.error(f"Webhook error: {str(e)}", exc_info=True)
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/manual/remediate/<ticket_key>', methods=['POST'])
def manual_remediation(ticket_key):
    """
    Manual endpoint to trigger remediation for a specific ticket
    Useful for testing: POST /manual/remediate/PROJ-123
    """
    try:
        process_remediation_ticket(ticket_key)
        return jsonify({
            'status': 'success',
            'message': f'Remediation triggered for {ticket_key}'
        }), 200
    except Exception as e:
        logger.error(f"Manual remediation error: {str(e)}", exc_info=True)
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    logger.info(f"Starting Auto-Remediation Service on port {port}")
    app.run(host='0.0.0.0', port=port, debug=False)

