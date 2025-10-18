# 🛠️ Auto-Remediation System

Intelligent automation system that monitors Jira tickets and automatically fixes issues using AI-powered analysis. When a ticket status changes to "In Progress" or "Remediate", the system analyzes and resolves the issue automatically.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## ✨ Features

### 🔒 AWS Security Auto-Remediation
- **S3 Bucket Security**: Automatically secure public S3 buckets
- **Block Public Access**: Enable S3 public access block settings
- **ACL Management**: Set bucket ACLs to private

### 🐛 Code Bug Auto-Remediation
- **AI-Powered Fixes**: Use GPT-4 to analyze and fix code issues
- **Automated PRs**: Create pull requests with fixes and explanations
- **Smart File Search**: Automatically identify relevant files in repositories
- **Unique Branches**: Timestamp-based branch names prevent conflicts

### 🤖 Intelligent Analysis
- **GPT Integration**: Full prompt and response logging
- **Multi-Type Support**: AWS, GitHub, manual interventions
- **Jira Comments**: Transparent AI reasoning and results
- **Manual Guidance**: Detailed steps when automation isn't possible

---

## 🚀 Quick Start

### 1. Prerequisites
```bash
# Required
- Python 3.9+
- Jira account with API access
- OpenAI API key

# Optional (based on use case)
- AWS CLI configured (for S3 remediation)
- GitHub Personal Access Token (for code fixes)
```

### 2. Installation
```bash
# Clone and setup
cd /home/ayush/Desktop/auto_remediate
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configuration
```bash
# Copy environment template
cp env.example .env

# Edit with your credentials
nano .env
```

**Required Variables:**
```bash
# Jira Configuration
JIRA_SERVER=https://your-company.atlassian.net
JIRA_EMAIL=your-email@company.com
JIRA_API_TOKEN=your_jira_token

# OpenAI Configuration  
OPENAI_API_KEY=sk-...

# Optional: GitHub (for code bug fixes)
GITHUB_TOKEN=ghp_...

# Optional: AWS (uses AWS CLI config by default)
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_DEFAULT_REGION=us-east-1
```

### 4. Start the System
```bash
# With webhook support (recommended)
./start_with_webhook.sh

# Or just the Flask app
python main.py
```

### 5. Setup Jira Webhook
See [docs/setup/SETUP_WEBHOOK.md](docs/setup/SETUP_WEBHOOK.md) for detailed instructions.

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| **Setup Guides** | |
| [Quick Start](QUICKSTART.md) | Get started in 5 minutes |
| [OpenAI Setup](docs/setup/SETUP_OPENAI.md) | Configure OpenAI API key |
| [Webhook Setup](docs/setup/SETUP_WEBHOOK.md) | Connect Jira webhooks |
| [Monitoring Guide](docs/setup/HOW_TO_MONITOR.md) | Monitor remediation progress |
| **Architecture** | |
| [How It Works](docs/setup/HOW_REMEDIATION_WORKS.md) | System architecture and flow |
| [Flow Diagrams](docs/diagrams/FLOW_DIAGRAM.md) | Visual workflow diagrams |
| [Project Structure](docs/setup/PROJECT_STRUCTURE.md) | Code organization |
| **Reference** | |
| [Examples](docs/setup/EXAMPLES.md) | Real-world usage examples |
| [Troubleshooting](docs/troubleshooting/) | Common issues and fixes |

---

## 💡 Usage Examples

### Example 1: Fix Public S3 Bucket

**Create Jira Ticket:**
```
Title: Public S3 Bucket - ayush-test-dev
Description: S3 bucket "ayush-test-dev" is publicly accessible.
Status: In Progress ← Change to this
```

**System Actions:**
1. ✅ Analyzes ticket with GPT
2. ✅ Identifies bucket: `ayush-test-dev`
3. ✅ Blocks public access
4. ✅ Updates Jira with results

**Result:** Bucket secured in < 5 seconds! 🎉

### Example 2: Fix Code Bug

**Create Jira Ticket:**
```
Title: Fix login validation bug
Description: User login fails when email has uppercase letters.

repository - https://github.com/company/backend
file - source/utils/auth.py
Status: In Progress ← Change to this
```

**System Actions:**
1. ✅ Analyzes code with GPT
2. ✅ Generates fix
3. ✅ Creates branch: `auto-fix/fix-login-validation-bug-1759473227`
4. ✅ Opens PR with explanation
5. ✅ Comments on Jira with PR link

**Result:** PR ready for review! 🚀

---

## 🔧 Utility Scripts

Located in `scripts/` directory:

| Script | Purpose |
|--------|---------|
| `check_status.py` | Check system health and recent activity |
| `test_connection.py` | Verify all API connections |
| `verify_github_token.py` | Test GitHub token permissions |
| `test_s3_direct.py` | Test S3 remediation directly |
| `monitor_remediation.sh` | Live log monitoring with colors |

**Usage:**
```bash
# Check system status
python scripts/check_status.py

# Test connections
python scripts/test_connection.py

# Monitor live logs
./monitor_remediation.sh
```

---

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────────┐
│  Jira       │ Webhook │  Flask           │
│  Ticket     ├────────>│  Application     │
│  (Status:   │         │  (main.py)       │
│  In Progress│         └────────┬─────────┘
└─────────────┘                  │
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
              ┌─────▼─────┐ ┌───▼────┐ ┌────▼─────┐
              │  OpenAI   │ │  AWS   │ │ GitHub   │
              │  Analyzer │ │ Handler│ │ Handler  │
              │  (GPT-4)  │ │  (S3)  │ │  (PRs)   │
              └───────────┘ └────────┘ └──────────┘
```

---

## 🔐 Security Best Practices

1. **Never commit `.env` file** - It contains sensitive credentials
2. **Use environment variables** in production (not `.env` files)
3. **Enable webhook signatures** in Jira (production)
4. **Use IAM roles** for AWS (not access keys)
5. **Fine-grained GitHub tokens** with minimal scopes
6. **HTTPS only** for webhook endpoints
7. **Rate limiting** on webhook endpoints

---

## 📊 Monitoring

### Real-Time Monitoring
```bash
# Colored log monitoring
./monitor_remediation.sh

# Check system status
python scripts/check_status.py
```

### What Gets Logged
- ✅ Full GPT prompts and responses
- ✅ AWS API calls and results
- ✅ GitHub operations (branches, PRs)
- ✅ Jira comments and updates
- ✅ Error traces and warnings

### Jira Comments
Every remediation adds comments to your Jira ticket:
- **AI Analysis**: What GPT detected and recommended
- **Actions Taken**: Specific changes made
- **Results**: Success/failure status
- **Manual Guidance**: Steps if automation can't proceed

---

## 🐛 Troubleshooting

### Quick Fixes

**Issue: Branch already exists error**
- ✅ **Fixed**: Branches now use timestamps (unique every time)

**Issue: GitHub 403 error**
- **Solution**: Update token with `repo` and `workflow` scopes
- See: [docs/troubleshooting/FIX_GITHUB_PERMISSIONS.md](docs/troubleshooting/FIX_GITHUB_PERMISSIONS.md)

**Issue: Webhook not triggering**
- **Solution**: Verify webhook URL ends with `/webhook/jira`
- See: [docs/troubleshooting/FIX_WEBHOOK_URL.txt](docs/troubleshooting/FIX_WEBHOOK_URL.txt)

**Issue: No file changes in PR**
- **Reason**: GPT needs more context (function name, line numbers)
- See: [docs/troubleshooting/REPO_WITHOUT_FILE.md](docs/troubleshooting/REPO_WITHOUT_FILE.md)

**Issue: Manual remediation**
- **Reason**: Issue too complex or requires human judgment
- See: [docs/troubleshooting/WHY_MANUAL.md](docs/troubleshooting/WHY_MANUAL.md)

---

## 📁 Project Structure

```
auto_remediate/
├── main.py                      # Flask application entry point
├── config.py                    # Configuration management
├── requirements.txt             # Python dependencies
├── env.example                  # Environment template
├── start_with_webhook.sh        # Start with ngrok tunnel
├── monitor_remediation.sh       # Log monitoring tool
│
├── remediation/                 # Core remediation modules
│   ├── openai_analyzer.py      # GPT-4 integration
│   ├── aws_handler.py          # AWS S3 remediation
│   └── github_handler.py       # GitHub PR creation
│
├── scripts/                     # Utility scripts
│   ├── check_status.py         # System health check
│   ├── test_connection.py      # API connection tests
│   ├── verify_github_token.py  # GitHub token validator
│   └── test_s3_direct.py       # Direct S3 testing
│
└── docs/                        # Documentation
    ├── setup/                   # Setup guides
    ├── troubleshooting/         # Problem solving
    └── diagrams/                # Architecture diagrams
```

---

## 🚢 Deployment

### Docker (Recommended)
```bash
# Build image
docker build -t auto-remediate .

# Run container
docker run -p 5000:5000 --env-file .env auto-remediate
```

### Docker Compose
```bash
docker-compose up -d
```

### Production Considerations
- Use **Gunicorn** or **uWSGI** (not Flask dev server)
- Enable **webhook signature verification**
- Use **Redis** for async task queue
- Add **rate limiting** middleware
- Setup **log aggregation** (ELK, CloudWatch)
- Use **secrets manager** (not .env files)

---

## 🤝 Contributing

1. Follow existing code style
2. Add tests for new features
3. Update documentation
4. Test with real Jira tickets

---

## 📜 License

MIT License - See LICENSE file for details

---

## 🗺️ Roadmap

- [x] AWS S3 bucket remediation
- [x] GitHub PR creation
- [x] GPT-4 analysis
- [x] Jira webhook integration
- [x] Timestamp-based branch names
- [ ] Azure/GCP support
- [ ] Celery async processing
- [ ] Slack/Teams notifications
- [ ] Web dashboard
- [ ] Automated testing
- [ ] Rollback functionality

---

## 💬 Support

**Need help?**
1. Check [docs/troubleshooting/](docs/troubleshooting/)
2. Review system logs
3. Run `python scripts/check_status.py`
4. Open an issue with full context

---

**Built with ❤️ for automated DevOps**

*Last updated: October 2025*
