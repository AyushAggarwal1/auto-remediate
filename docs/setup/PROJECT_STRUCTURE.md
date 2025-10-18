# Project Structure

```
auto_remediate/
│
├── main.py                         # Main Flask application with webhook handlers
├── config.py                       # Configuration management
├── requirements.txt                # Python dependencies
├── env.example                     # Environment variables template
│
├── remediation/                    # Remediation modules
│   ├── __init__.py
│   ├── openai_analyzer.py         # OpenAI integration for analysis
│   ├── aws_handler.py             # AWS S3 remediation handler
│   └── github_handler.py          # GitHub PR creation handler
│
├── run.sh                          # Startup script
├── test_manual.py                  # Manual testing script
│
├── Dockerfile                      # Docker image configuration
├── docker-compose.yml              # Docker Compose setup
│
├── README.md                       # Full documentation
├── QUICKSTART.md                   # Quick start guide
├── EXAMPLES.md                     # Example use cases
└── PROJECT_STRUCTURE.md           # This file
```

## File Descriptions

### Core Application

- **main.py**: Entry point for the Flask application
  - Webhook endpoint for Jira events
  - Manual remediation trigger endpoint
  - Health check endpoint
  - Orchestrates the remediation workflow

- **config.py**: Configuration management
  - Environment variable loading
  - Configuration validation
  - Development/Production configs

### Remediation Modules

- **openai_analyzer.py**: OpenAI Integration
  - Analyzes Jira ticket title and description
  - Determines remediation type
  - Generates code fixes for bugs
  - Returns structured JSON with remediation plan

- **aws_handler.py**: AWS Resource Handler
  - S3 bucket remediation
  - Block public access
  - Set private ACLs
  - Enable encryption
  - Get bucket information

- **github_handler.py**: GitHub Integration
  - Create feature branches
  - Apply code fixes
  - Create Pull Requests
  - Generate fix documentation

### Scripts and Tools

- **run.sh**: Startup script
  - Creates virtual environment
  - Installs dependencies
  - Validates configuration
  - Starts Flask application

- **test_manual.py**: Testing utility
  - Test S3 remediation
  - Test GitHub PR creation
  - Test OpenAI analysis
  - Interactive test menu

### Configuration

- **env.example**: Environment template
  - Jira credentials
  - OpenAI API key
  - GitHub token
  - AWS credentials
  - Application settings

- **requirements.txt**: Python packages
  - Flask (web framework)
  - jira (Jira API client)
  - openai (OpenAI API client)
  - PyGithub (GitHub API client)
  - boto3 (AWS SDK)

### Docker

- **Dockerfile**: Container image
  - Python 3.11 base
  - Application dependencies
  - Security (non-root user)
  - Health checks

- **docker-compose.yml**: Container orchestration
  - Service configuration
  - Environment variables
  - Volume mounts
  - Health checks

### Documentation

- **README.md**: Complete documentation
  - Features and architecture
  - Installation instructions
  - Configuration guide
  - API endpoints
  - Troubleshooting

- **QUICKSTART.md**: Quick start guide
  - 5-minute setup
  - Basic testing
  - Common commands

- **EXAMPLES.md**: Real-world examples
  - S3 bucket remediation
  - Code bug fixes
  - Ticket format best practices

## Workflow Overview

```
┌──────────────────────────────────────────────────────────────┐
│                         JIRA TICKET                          │
│  Title: Public S3 Bucket - my-bucket                        │
│  Status: Remediate                                           │
└────────────────────┬─────────────────────────────────────────┘
                     │ Webhook
                     ▼
┌──────────────────────────────────────────────────────────────┐
│                     MAIN.PY (Flask App)                      │
│  • Receives webhook from Jira                                │
│  • Fetches ticket details                                    │
│  • Orchestrates remediation flow                             │
└────────────────────┬─────────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────────┐
│               OPENAI_ANALYZER.PY                             │
│  • Analyzes title + description                              │
│  • Determines remediation type                               │
│  • Generates solution plan                                   │
└────────────────────┬─────────────────────────────────────────┘
                     │
         ┌───────────┴───────────┐
         ▼                       ▼
┌─────────────────────┐  ┌─────────────────────┐
│   AWS_HANDLER.PY    │  │ GITHUB_HANDLER.PY   │
│  • S3 remediation   │  │  • Create branch     │
│  • Block public     │  │  • Apply fix         │
│  • Set private ACL  │  │  • Create PR         │
│  • Enable encrypt   │  │  • Add docs          │
└──────────┬──────────┘  └──────────┬──────────┘
           │                        │
           └────────────┬───────────┘
                        ▼
┌──────────────────────────────────────────────────────────────┐
│                     RESULT TO JIRA                           │
│  • Add comment with results                                  │
│  • Include PR link (if code bug)                            │
│  • Report success/failure                                    │
└──────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **Flask**: Web framework for webhooks and API
- **Python 3.11**: Core programming language
- **Gunicorn**: Production WSGI server

### Integrations
- **Jira API**: Ticket management and updates
- **OpenAI API (GPT-4)**: Issue analysis and code generation
- **GitHub API**: Repository operations and PR creation
- **AWS SDK (Boto3)**: AWS resource management

### DevOps
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **AWS CLI**: Cloud resource access

## Key Features

### 1. Automated Issue Analysis
- Uses GPT-4 to understand natural language descriptions
- Identifies remediation type automatically
- Extracts structured data from unstructured text

### 2. AWS Security Remediation
- S3 public access blocking
- ACL management
- Encryption enablement
- Idempotent operations

### 3. Code Bug Fixing
- AI-powered code fix generation
- Automated PR creation
- Documentation generation
- Branch management

### 4. Jira Integration
- Webhook-driven automation
- Real-time ticket updates
- Comment with results
- Manual trigger option

## Extension Points

### Adding New Remediation Types

1. **Update OpenAI Analyzer** (`openai_analyzer.py`)
   ```python
   # Add new type to system prompt
   "4. new_type - Description"
   ```

2. **Create New Handler** (`remediation/new_handler.py`)
   ```python
   class NewHandler:
       def remediate(self, analysis):
           # Implementation
           pass
   ```

3. **Register in Main** (`main.py`)
   ```python
   elif remediation_type == 'new_type':
       result = new_handler.remediate(analysis)
   ```

### Supported Remediation Types

Current:
- `aws_s3_security` - S3 bucket security issues
- `code_bug` - Code bugs requiring PRs
- `manual` - Requires human intervention

Easy to add:
- `aws_iam_security` - IAM policy issues
- `aws_rds_security` - RDS security issues
- `docker_security` - Container security
- `infrastructure_code` - Terraform/CloudFormation fixes
- And more...

## Security Considerations

### API Key Management
- Store in `.env` (never commit)
- Use secrets management in production
- Rotate keys regularly

### AWS Permissions
- Use IAM roles in production
- Apply least privilege
- Enable CloudTrail logging

### GitHub Access
- Use fine-grained tokens
- Limit to specific repositories
- Enable branch protection

### Webhook Security
- Add signature verification
- Use HTTPS only
- Implement rate limiting

## Monitoring and Observability

### Logs
- Application logs: `app.log`
- Docker logs: `docker logs auto-remediate`

### Health Checks
- Endpoint: `GET /health`
- Docker health check every 30s
- Kubernetes liveness/readiness probes

### Metrics to Monitor
- Webhook event rate
- Remediation success rate
- OpenAI API latency
- AWS API errors
- GitHub API errors

## Testing Strategy

### Unit Tests (To Add)
- OpenAI response parsing
- AWS handler methods
- GitHub handler methods

### Integration Tests
- Use `test_manual.py`
- Test each remediation type
- Verify end-to-end flow

### Manual Testing
- Create test Jira tickets
- Use manual trigger endpoint
- Verify results in AWS/GitHub

## Deployment Options

### Local Development
```bash
./run.sh
```

### Docker
```bash
docker-compose up -d
```

### Kubernetes
```yaml
# Deploy as K8s Deployment
# Add secrets for credentials
# Use LoadBalancer or Ingress
```

### Cloud Platforms
- **AWS**: ECS, Fargate, or Lambda
- **GCP**: Cloud Run or GKE
- **Azure**: Container Instances or AKS

## Performance Considerations

### Bottlenecks
- OpenAI API latency (2-5 seconds)
- AWS API rate limits
- GitHub API rate limits

### Optimizations
- Add Redis for async processing
- Use Celery for background tasks
- Cache OpenAI responses
- Batch AWS operations

### Scalability
- Horizontal scaling: Run multiple instances
- Load balancing: Use nginx or cloud LB
- Queue system: For high webhook volume

## Future Enhancements

- [ ] Async task processing with Celery
- [ ] Web dashboard for monitoring
- [ ] Slack/Teams notifications
- [ ] More cloud providers (Azure, GCP)
- [ ] Automated rollback on failure
- [ ] Machine learning for classification
- [ ] Integration tests
- [ ] Metrics and observability
- [ ] Multi-tenant support
- [ ] Approval workflows

## Contributing

When adding new features:
1. Follow existing code structure
2. Add to appropriate module in `remediation/`
3. Update documentation
4. Add tests
5. Update examples

## License

MIT License - See LICENSE file

---

**Project Status**: Production Ready ✅
**Last Updated**: October 3, 2025
**Version**: 1.0.0

