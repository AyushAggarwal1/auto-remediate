# Quick Start Guide

Get the Auto-Remediation System running in 5 minutes!

## Prerequisites

- Python 3.9+
- pip
- OpenAI API Key
- Jira API Token

## Setup Steps

### 1. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy environment template
cp env.example .env

# Edit with your credentials
nano .env  # or use your favorite editor
```

**Minimum required variables:**
```bash
JIRA_SERVER=https://your-company.atlassian.net
JIRA_EMAIL=your-email@company.com
JIRA_API_TOKEN=your_jira_token
OPENAI_API_KEY=sk-your-openai-key
```

### 3. Test the System

```bash
# Run interactive test
python test_manual.py
```

This will test OpenAI analysis without making actual changes.

### 4. Start the Server

```bash
# Using the startup script
./run.sh

# Or manually
python main.py
```

The server will start on `http://localhost:5000`

### 5. Configure Jira Webhook

1. Go to your Jira project settings
2. Navigate to: **Automation** or **Webhooks**
3. Create a new webhook:
   - **URL**: `http://your-server:5000/webhook/jira`
   - **Events**: Issue Updated
   - **Status**: Enabled

## Testing Your First Remediation

### Test Case 1: S3 Bucket Security

1. Create a Jira ticket:
   ```
   Title: Public S3 Bucket - my-test-bucket
   Description: S3 bucket "my-test-bucket" is publicly accessible
   ```

2. Change ticket status to: **Remediate**

3. Watch the magic happen! ✨
   - System analyzes the issue
   - Blocks public access
   - Sets bucket to private
   - Comments on the ticket

### Test Case 2: Code Bug Fix

1. Create a Jira ticket:
   ```
   Title: Fix bug in authentication
   Description: Bug in user authentication logic
   Repository: yourname/your-repo
   File: src/auth.py
   ```

2. Change ticket status to: **Remediate**

3. System will:
   - Analyze the bug
   - Generate a fix
   - Create a Pull Request
   - Comment on the ticket with PR link

## Manual Testing (No Jira Required)

Use the manual endpoint for testing:

```bash
# Test with a specific Jira ticket
curl -X POST http://localhost:5000/manual/remediate/PROJ-123
```

## Troubleshooting

### "Module not found" error
```bash
# Make sure you're in the virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

### "Missing environment variables"
```bash
# Check your .env file
cat .env

# Make sure all required variables are set
# - JIRA_SERVER
# - JIRA_EMAIL
# - JIRA_API_TOKEN
# - OPENAI_API_KEY
```

### Webhook not working
```bash
# Check the server is running
curl http://localhost:5000/health

# Check logs
tail -f app.log
```

### AWS remediation not working
```bash
# Configure AWS CLI
aws configure

# Or set environment variables in .env
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_DEFAULT_REGION=us-east-1
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Configure additional remediation types
- Set up monitoring and alerts
- Deploy to production

## Common Commands

```bash
# Start the server
./run.sh

# Run manual tests
python test_manual.py

# Check health
curl http://localhost:5000/health

# Trigger manual remediation
curl -X POST http://localhost:5000/manual/remediate/TICKET-123

# View logs
tail -f app.log

# Stop the server
Ctrl+C
```

## Support

For issues:
1. Check logs: `tail -f app.log`
2. Verify environment: `cat .env`
3. Test OpenAI: `python test_manual.py` (option 3)
4. Check README: [README.md](README.md)

## Security Notes

⚠️ **Important:**
- Never commit `.env` file to git
- Use IAM roles in production
- Enable webhook signature verification
- Use HTTPS in production
- Review all PRs before merging

---

**Ready to automate! 🚀**

