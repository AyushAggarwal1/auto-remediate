# 📚 Documentation Index

Welcome to the Auto-Remediation System documentation! This directory contains all guides, troubleshooting docs, and reference materials.

---

## 📂 Directory Structure

```
docs/
├── setup/               # Setup and configuration guides
├── troubleshooting/     # Problem-solving and fixes
├── diagrams/            # Architecture and flow diagrams
└── README.md           # This file
```

---

## 🚀 Setup Guides (`docs/setup/`)

Essential guides to get your system running:

| Guide | Description |
|-------|-------------|
| [SETUP_OPENAI.md](setup/SETUP_OPENAI.md) | Configure OpenAI API key and test connection |
| [SETUP_WEBHOOK.md](setup/SETUP_WEBHOOK.md) | Setup Jira webhook with ngrok |
| [HOW_TO_MONITOR.md](setup/HOW_TO_MONITOR.md) | Monitor remediation progress in real-time |
| [HOW_REMEDIATION_WORKS.md](setup/HOW_REMEDIATION_WORKS.md) | Understand the system architecture |
| [PROJECT_STRUCTURE.md](setup/PROJECT_STRUCTURE.md) | Code organization and module breakdown |
| [EXAMPLES.md](setup/EXAMPLES.md) | Real-world usage examples |

**Quick Start Path:**
1. Start with [SETUP_OPENAI.md](setup/SETUP_OPENAI.md)
2. Then [SETUP_WEBHOOK.md](setup/SETUP_WEBHOOK.md)
3. Finally [HOW_TO_MONITOR.md](setup/HOW_TO_MONITOR.md)

---

## 🐛 Troubleshooting (`docs/troubleshooting/`)

Fixes for common issues encountered during development:

| Issue | Document | What It Fixes |
|-------|----------|---------------|
| **Branch conflicts** | [BRANCH_NAME_FIX.md](troubleshooting/BRANCH_NAME_FIX.md) | 422 "Reference already exists" error |
| **GitHub permissions** | [FIX_GITHUB_PERMISSIONS.md](troubleshooting/FIX_GITHUB_PERMISSIONS.md) | 403 "Resource not accessible" error |
| **Webhook 404s** | [FIX_WEBHOOK_URL.txt](troubleshooting/FIX_WEBHOOK_URL.txt) | Webhook requests hitting wrong endpoint |
| **Repo parsing** | [GITHUB_FIX_SUMMARY.md](troubleshooting/GITHUB_FIX_SUMMARY.md) | Repository URL parsing issues |
| **Manual tickets** | [WHY_MANUAL.md](troubleshooting/WHY_MANUAL.md) | Why some tickets need manual intervention |
| **GPT examples** | [EXAMPLE_GPT_INTERACTION.md](troubleshooting/EXAMPLE_GPT_INTERACTION.md) | Understanding GPT's decision-making |
| **Missing files** | [REPO_WITHOUT_FILE.md](troubleshooting/REPO_WITHOUT_FILE.md) | Handling code bugs without file paths |

**When you see an error:**
1. Check the error message
2. Find matching document above
3. Follow the fix steps

---

## 🎨 Architecture Diagrams (`docs/diagrams/`)

Visual representations of system flows:

| Diagram | Format | Description |
|---------|--------|-------------|
| [FLOW_DIAGRAM.md](diagrams/FLOW_DIAGRAM.md) | Mermaid | Complete system flowchart |
| [SIMPLE_FLOW.txt](diagrams/SIMPLE_FLOW.txt) | ASCII | Quick text-based flows |
| [COMPLETE_FLOW.txt](diagrams/COMPLETE_FLOW.txt) | ASCII | Detailed step-by-step flow |
| [COMPLETE_AUTO_REMEDIATION_FLOW.md](diagrams/COMPLETE_AUTO_REMEDIATION_FLOW.md) | Markdown | Real examples with logs |
| [REMEDIATION_VISUAL.txt](diagrams/REMEDIATION_VISUAL.txt) | ASCII | Visual component diagram |
| [QUICK_START_MONITORING.txt](diagrams/QUICK_START_MONITORING.txt) | ASCII | Monitoring flow |

**Best for beginners:**
- Start with [SIMPLE_FLOW.txt](diagrams/SIMPLE_FLOW.txt)
- Then read [COMPLETE_AUTO_REMEDIATION_FLOW.md](diagrams/COMPLETE_AUTO_REMEDIATION_FLOW.md)

---

## 🔍 Quick Reference

### Common Tasks

**Testing the system:**
```bash
# Test all connections
python scripts/test_connection.py

# Test S3 directly
python scripts/test_s3_direct.py

# Verify GitHub token
python scripts/verify_github_token.py

# Check overall status
python scripts/check_status.py
```

**Monitoring:**
```bash
# Live colored logs
./monitor_remediation.sh

# View GPT interactions
./scripts/view_gpt_logs.sh
```

**Starting the system:**
```bash
# With webhook tunnel
./start_with_webhook.sh

# Just the Flask app
python main.py
```

---

## 📖 Documentation by Use Case

### I want to...

**...understand how it works**
1. Read [setup/HOW_REMEDIATION_WORKS.md](setup/HOW_REMEDIATION_WORKS.md)
2. View [diagrams/FLOW_DIAGRAM.md](diagrams/FLOW_DIAGRAM.md)
3. Check [diagrams/COMPLETE_AUTO_REMEDIATION_FLOW.md](diagrams/COMPLETE_AUTO_REMEDIATION_FLOW.md)

**...fix S3 buckets**
1. Setup AWS credentials
2. Create Jira ticket with bucket name
3. Change ticket status to "In Progress"
4. Watch [setup/HOW_TO_MONITOR.md](setup/HOW_TO_MONITOR.md)

**...fix code bugs**
1. Get GitHub token: [troubleshooting/FIX_GITHUB_PERMISSIONS.md](troubleshooting/FIX_GITHUB_PERMISSIONS.md)
2. Create Jira ticket with repo and file
3. Review examples: [setup/EXAMPLES.md](setup/EXAMPLES.md)

**...troubleshoot errors**
1. Check error message
2. Find matching doc in [troubleshooting/](troubleshooting/)
3. Run diagnostic scripts from `scripts/`

**...deploy to production**
1. Review security in main [README.md](../README.md)
2. Use Docker setup
3. Enable webhook signatures
4. Setup log aggregation

---

## 🆘 Getting Help

### Troubleshooting Steps:
1. ✅ Check [troubleshooting/](troubleshooting/) directory
2. ✅ Review system logs: `tail -f logs/app.log`
3. ✅ Run health check: `python scripts/check_status.py`
4. ✅ Test connections: `python scripts/test_connection.py`
5. ✅ Search error message in docs

### Still stuck?
1. Gather logs and error messages
2. Note what you were trying to do
3. Check which credentials are configured
4. Open an issue with full context

---

## 📝 Documentation Maintenance

**When adding new features:**
- Update [setup/EXAMPLES.md](setup/EXAMPLES.md) with examples
- Add flow to [diagrams/](diagrams/)
- Update main [README.md](../README.md)

**When fixing bugs:**
- Document in [troubleshooting/](troubleshooting/)
- Add error patterns to search for
- Include fix verification steps

---

## 🗂️ Related Files

**In project root:**
- `README.md` - Main project documentation
- `QUICKSTART.md` - 5-minute setup guide
- `env.example` - Environment variable template

**In scripts/ directory:**
- Various testing and utility scripts
- See main README for full list

---

## 📊 Documentation Statistics

- **Setup Guides**: 6 documents
- **Troubleshooting**: 7 fixes documented
- **Diagrams**: 6 visual references
- **Test Scripts**: 8 utilities
- **Total**: 27+ reference documents

---

**Questions?** Check the [troubleshooting](troubleshooting/) directory first, or run diagnostic scripts from `scripts/`.

*Documentation last updated: October 2025*

