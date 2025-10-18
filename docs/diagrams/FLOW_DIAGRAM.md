# 🔄 Auto-Remediation System - Flow Diagrams

## 📊 Complete System Flow Diagram

```mermaid
graph TD
    A[User Changes Jira Ticket Status] -->|Status: In Progress| B[Jira Cloud]
    B -->|Webhook POST| C[ngrok Tunnel]
    C -->|Forwards to| D[Flask Server :5000]
    
    D -->|Receives Webhook| E{Check Webhook Event}
    E -->|Not issue_updated| F[Return: Ignored]
    E -->|Is issue_updated| G{Check Status Change}
    
    G -->|Not In Progress/Remediate| F
    G -->|Is In Progress/Remediate| H[Extract Ticket Key]
    
    H --> I[Fetch Ticket from Jira API]
    I --> J[Get Title & Description]
    J --> K[Add Comment: Started]
    
    K --> L[Send to OpenAI GPT-4]
    L --> M[AI Analyzes Ticket]
    M --> N{Identify Issue Type}
    
    N -->|aws_s3_security| O[AWS Handler]
    N -->|code_bug| P[GitHub Handler]
    N -->|Unknown| Q[Manual Comment]
    
    O --> R[Block Public Access]
    R --> S[Set Private ACL]
    S --> T[Enable Encryption]
    T --> U[Verify Changes]
    
    P --> V[Get Code from GitHub]
    V --> W[Generate Fix with AI]
    W --> X[Create Branch]
    X --> Y[Commit Fix]
    Y --> Z[Create Pull Request]
    
    U --> AA[Format Success Message]
    Z --> AA
    Q --> AB[Format Manual Message]
    
    AA --> AC[Add Comment to Jira]
    AB --> AC
    AC --> AD[Return Success Response]
    
    style A fill:#e1f5ff
    style D fill:#fff3cd
    style L fill:#d4edda
    style O fill:#f8d7da
    style P fill:#d1ecf1
    style AC fill:#d4edda
```

---

## 🎯 High-Level Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        AUTO-REMEDIATION FLOW                            │
└─────────────────────────────────────────────────────────────────────────┘

    👤 User                🎫 Jira              🤖 System           ☁️  Cloud
     │                      │                      │                  │
     │   Change Status      │                      │                  │
     │─────────────────────>│                      │                  │
     │   to "In Progress"   │                      │                  │
     │                      │                      │                  │
     │                      │   Webhook Event      │                  │
     │                      │─────────────────────>│                  │
     │                      │                      │                  │
     │                      │                      │  Get Ticket      │
     │                      │<─────────────────────│                  │
     │                      │                      │                  │
     │                      │                      │  Analyze (AI)    │
     │                      │                      │─────────────────>│
     │                      │                      │  OpenAI GPT-4    │
     │                      │                      │<─────────────────│
     │                      │                      │  Analysis Result │
     │                      │                      │                  │
     │                      │                      │  Execute Fix     │
     │                      │                      │─────────────────>│
     │                      │                      │  AWS/GitHub      │
     │                      │                      │<─────────────────│
     │                      │                      │  Fix Complete    │
     │                      │                      │                  │
     │                      │   Update Comment     │                  │
     │                      │<─────────────────────│                  │
     │  View Results        │                      │                  │
     │<─────────────────────│                      │                  │
     │  ✅ Fixed!           │                      │                  │
     │                      │                      │                  │
```

---

## 🔒 S3 Bucket Remediation - Detailed Flow

```mermaid
sequenceDiagram
    participant User
    participant Jira
    participant Flask
    participant OpenAI
    participant AWS
    
    User->>Jira: Change status to "In Progress"
    Jira->>Flask: POST /webhook/jira
    Flask->>Jira: Fetch ticket details
    Jira-->>Flask: Title: "Public S3 Bucket - my-bucket"
    Flask->>Jira: Add comment "Started..."
    
    Flask->>OpenAI: Analyze ticket
    Note over OpenAI: GPT-4 understands:<br/>- Bucket name<br/>- Issue type<br/>- Required action
    OpenAI-->>Flask: type: aws_s3_security<br/>bucket: my-bucket
    
    Flask->>AWS: put_public_access_block()
    AWS-->>Flask: Success
    Flask->>AWS: put_bucket_acl('private')
    AWS-->>Flask: Success
    Flask->>AWS: verify changes
    AWS-->>Flask: Confirmed
    
    Flask->>Jira: Add comment "✅ Completed!"
    Jira-->>User: Notification
```

---

## 🐛 Code Bug Remediation - Detailed Flow

```mermaid
sequenceDiagram
    participant User
    participant Jira
    participant Flask
    participant OpenAI
    participant GitHub
    
    User->>Jira: Status → "In Progress"
    Jira->>Flask: Webhook: issue_updated
    Flask->>Jira: Get ticket
    Jira-->>Flask: "SQL injection in login.py"
    
    Flask->>OpenAI: Analyze bug
    OpenAI-->>Flask: type: code_bug<br/>repo: owner/repo<br/>file: login.py
    
    Flask->>GitHub: Get current code
    GitHub-->>Flask: Current login.py content
    
    Flask->>OpenAI: Generate fix for code
    OpenAI-->>Flask: Fixed code + explanation
    
    Flask->>GitHub: Create branch "auto-fix/..."
    Flask->>GitHub: Commit fixed code
    Flask->>GitHub: Create Pull Request
    GitHub-->>Flask: PR URL
    
    Flask->>Jira: Comment with PR link
    Jira-->>User: Notification + PR link
```

---

## 🔄 Webhook Processing Logic

```
┌─────────────────────────────────────────────────────────────┐
│                  WEBHOOK HANDLER FLOW                       │
└─────────────────────────────────────────────────────────────┘

    POST /webhook/jira
           ↓
    ┌──────────────┐
    │ Validate     │
    │ Request      │
    └──────┬───────┘
           ↓
    ┌──────────────────────────────┐
    │ Is event = issue_updated?    │
    └──────┬───────────────────────┘
           ↓ Yes
    ┌──────────────────────────────┐
    │ Extract changelog items      │
    └──────┬───────────────────────┘
           ↓
    ┌──────────────────────────────┐
    │ Loop through changes         │
    └──────┬───────────────────────┘
           ↓
    ┌───────────────────────────────────────┐
    │ Is field = status?                    │
    └──────┬────────────────────────────────┘
           ↓ Yes
    ┌───────────────────────────────────────┐
    │ Is new status = "In Progress" or      │
    │                 "Remediate"?          │
    └──────┬────────────────────────────────┘
           ↓ Yes
    ┌──────────────┐
    │ Extract      │
    │ Ticket Key   │
    └──────┬───────┘
           ↓
    ┌─────────────────────────────┐
    │ process_remediation_ticket()│
    └─────────────────────────────┘
           ↓
    Return 200 OK
```

---

## 🤖 AI Analysis Flow

```
┌───────────────────────────────────────────────────────────────────┐
│                       OpenAI ANALYSIS                             │
└───────────────────────────────────────────────────────────────────┘

Input:
┌─────────────────────────────────────────────┐
│ Title: "Public S3 Bucket - production-data" │
│ Description: "Bucket is publicly accessible"│
└─────────────────────────────────────────────┘
                    ↓
            Send to OpenAI
                    ↓
┌─────────────────────────────────────────────────────────────┐
│ System Prompt:                                              │
│ "You are a DevOps expert. Analyze and classify issues."    │
│                                                              │
│ User Prompt:                                                │
│ "Analyze this issue and provide remediation plan..."       │
└─────────────────────────────────────────────────────────────┘
                    ↓
        GPT-4 Processing (2-3s)
                    ↓
┌─────────────────────────────────────────────────────────────┐
│ AI Understands:                                             │
│ ✓ Issue Type: AWS S3 Security                              │
│ ✓ Bucket Name: production-data (extracted from text)       │
│ ✓ Action: make_private                                     │
│ ✓ Priority: High (based on keywords)                       │
└─────────────────────────────────────────────────────────────┘
                    ↓
Output (Structured JSON):
┌─────────────────────────────────────────────┐
│ {                                           │
│   "type": "aws_s3_security",               │
│   "solution": "Block public access...",    │
│   "details": {                             │
│     "bucket_name": "production-data",      │
│     "action": "make_private"               │
│   }                                         │
│ }                                           │
└─────────────────────────────────────────────┘
                    ↓
        Route to AWS Handler
```

---

## 🔐 AWS S3 Remediation Steps

```
┌─────────────────────────────────────────────────────────────┐
│              AWS S3 REMEDIATION FLOW                        │
└─────────────────────────────────────────────────────────────┘

Analysis Result: bucket = "my-bucket", action = "make_private"
                           ↓
            ┌──────────────────────────┐
            │ Initialize S3 Client     │
            └────────────┬─────────────┘
                         ↓
            ┌──────────────────────────┐
            │ Step 1: Block Public     │
            │ Access                   │
            └────────────┬─────────────┘
                         ↓
        ┌────────────────────────────────────┐
        │ s3.put_public_access_block()       │
        │ - BlockPublicAcls = True           │
        │ - IgnorePublicAcls = True          │
        │ - BlockPublicPolicy = True         │
        │ - RestrictPublicBuckets = True     │
        └────────────┬───────────────────────┘
                     ↓
                  Success?
                  /      \
               Yes         No
                ↓           ↓
            ✅ Continue  ❌ Log Error
                ↓
        ┌────────────────────────────┐
        │ Step 2: Set Private ACL    │
        └────────────┬───────────────┘
                     ↓
        ┌────────────────────────────┐
        │ s3.put_bucket_acl()        │
        │ ACL = 'private'            │
        └────────────┬───────────────┘
                     ↓
                  Success?
                  /      \
               Yes         No (ACLs disabled?)
                ↓           ↓
            ✅ Good    ℹ️  Already secure
                ↓
        ┌────────────────────────────┐
        │ Step 3: Verify Changes     │
        └────────────┬───────────────┘
                     ↓
        ┌────────────────────────────┐
        │ s3.get_public_access_block()│
        │ Confirm settings applied    │
        └────────────┬───────────────┘
                     ↓
        ┌────────────────────────────┐
        │ Compile Results            │
        │ - What changed             │
        │ - Success/Failure          │
        │ - Error messages           │
        └────────────┬───────────────┘
                     ↓
        Return {
          success: true,
          message: "✅ Blocked all public access..."
        }
```

---

## 📊 Decision Tree

```
                    Webhook Received
                           ↓
                    ┌──────────────┐
                    │ Event Type?  │
                    └──────┬───────┘
                           ↓
            ┌──────────────┴──────────────┐
            ↓                             ↓
    issue_updated                    OTHER
            ↓                             ↓
    ┌──────────────┐              Return: Ignored
    │Status Change?│
    └──────┬───────┘
           ↓
    ┌──────┴──────────────────────┐
    ↓                              ↓
In Progress/                    OTHER
Remediate                          ↓
    ↓                       Return: Ignored
Get Ticket
    ↓
Analyze with AI
    ↓
┌───┴────────────────────┐
↓                        ↓
aws_s3_security      code_bug
↓                        ↓
AWS Handler          GitHub Handler
↓                        ↓
Block Public         Get Code
Access                   ↓
↓                    Generate Fix
Set Private ACL          ↓
↓                    Create Branch
Verify                   ↓
↓                    Create PR
Update Jira              ↓
                     Update Jira
```

---

## ⏱️ Timeline Flow

```
TIME    EVENT                           WHERE
─────────────────────────────────────────────────────────────

0:00    User changes status             Jira UI
        ↓
0:01    Webhook sent                    Jira → Internet
        ↓
0:02    Webhook received                ngrok → Flask
        POST /webhook/jira 200
        ↓
0:03    Fetch ticket details            Flask → Jira API
        ↓
0:04    Add "started" comment           Flask → Jira API
        ↓
0:05    Send to OpenAI                  Flask → OpenAI API
        "Analyze this issue..."
        ↓
0:07    Receive AI analysis             OpenAI → Flask
        type: aws_s3_security
        ↓
0:08    Call AWS API                    Flask → AWS
        put_public_access_block()
        ↓
0:09    Call AWS API                    Flask → AWS
        put_bucket_acl()
        ↓
0:10    Verify changes                  Flask → AWS
        get_public_access_block()
        ↓
0:11    Add success comment             Flask → Jira API
        "✅ Completed!"
        ↓
0:12    User sees result                Jira UI
        ✅ Bucket secured!

Total: ~12 seconds
```

---

## 🔄 Data Flow

```
┌──────────┐
│ Jira     │
│ Webhook  │────┐
└──────────┘    │
                ↓
        ┌───────────────┐
        │  Flask Server │
        │  (main.py)    │
        └───────┬───────┘
                ↓
        ┌───────────────────┐
        │ Jira API          │
        │ Get Ticket Data   │
        └───────┬───────────┘
                ↓
    ┌─────────────────────────┐
    │ OpenAI Analyzer         │
    │ (openai_analyzer.py)    │
    └─────────┬───────────────┘
              ↓
    ┌─────────┴─────────┐
    ↓                   ↓
┌───────────┐    ┌─────────────┐
│ AWS       │    │ GitHub      │
│ Handler   │    │ Handler     │
└─────┬─────┘    └──────┬──────┘
      ↓                  ↓
┌───────────┐    ┌─────────────┐
│ AWS S3    │    │ GitHub API  │
│ API       │    │             │
└─────┬─────┘    └──────┬──────┘
      │                  │
      └────────┬─────────┘
               ↓
        ┌────────────┐
        │ Jira API   │
        │ Comment    │
        └────────────┘
```

---

## 🎭 State Machine

```
                    ┌──────────┐
                    │  IDLE    │
                    └────┬─────┘
                         ↓ Webhook
                    ┌──────────┐
                    │ RECEIVED │
                    └────┬─────┘
                         ↓ Valid
                    ┌──────────┐
                    │ FETCHING │
                    └────┬─────┘
                         ↓ Got data
                    ┌──────────┐
                    │ANALYZING │
                    └────┬─────┘
                         ↓ AI done
                ┌────────┴─────────┐
                ↓                  ↓
        ┌──────────┐      ┌──────────┐
        │ FIXING_  │      │ FIXING_  │
        │   AWS    │      │  GITHUB  │
        └────┬─────┘      └────┬─────┘
             │                 │
             └────────┬────────┘
                      ↓
                ┌──────────┐
                │VERIFYING │
                └────┬─────┘
                     ↓
                ┌──────────┐
                │REPORTING │
                └────┬─────┘
                     ↓
                ┌──────────┐
                │COMPLETE  │
                └──────────┘
```

---

## 📱 Component Interaction

```
┌─────────────────────────────────────────────────────────────┐
│                      SYSTEM ARCHITECTURE                    │
└─────────────────────────────────────────────────────────────┘

┌──────────┐      ┌──────────┐      ┌──────────┐
│  Jira    │◄────►│  Flask   │◄────►│ OpenAI   │
│  Cloud   │      │  Server  │      │ GPT-4    │
└──────────┘      └────┬─────┘      └──────────┘
                       │
        ┌──────────────┼──────────────┐
        ↓              ↓              ↓
┌──────────┐  ┌──────────┐  ┌──────────┐
│   AWS    │  │  GitHub  │  │  ngrok   │
│   S3     │  │   API    │  │  Tunnel  │
└──────────┘  └──────────┘  └──────────┘
```

---

## 🎯 Summary Flow

```
1. TRIGGER
   Jira Status → "In Progress"

2. RECEIVE
   Webhook → Flask Server

3. FETCH
   Get Ticket Details

4. ANALYZE
   OpenAI → Understand Issue

5. EXECUTE
   AWS/GitHub → Fix Issue

6. VERIFY
   Check Fix Applied

7. REPORT
   Update Jira Ticket

8. COMPLETE
   User Sees Result
```

---

**View in diagram tools:**
- Mermaid diagrams work in: GitHub, GitLab, VS Code (with extension)
- Copy diagram sections to: draw.io, lucidchart for editing
- ASCII diagrams work everywhere!

