# 🔍 How to Know Remediation is in Progress

## 🎯 Quick Answer

**5 Ways to Monitor:**

### 1️⃣ **Watch Jira Ticket in Real-Time** ⭐ EASIEST
- Open your Jira ticket in browser
- Watch the Activity/Comments section
- Within 10-15 seconds, you'll see automated comments appear:
  ```
  🎯 Auto-remediation process started...
  ✅ Auto-remediation completed successfully!
  ```

### 2️⃣ **Terminal Logs** ⭐ MOST DETAILED
```bash
# In the terminal where server is running, you'll see:
```
```
🎯 Processing ticket: JIRATEST-1765720
🔍 Analyzing with OpenAI...
📋 Remediation type: aws_s3_security
⚙️  Remediating S3 bucket: sourabh-testing-bucket
✅ Successfully blocked public access
💬 Adding comment to Jira...
```

### 3️⃣ **Colored Monitor** ⭐ BEST EXPERIENCE
```bash
./monitor_remediation.sh
```
Shows real-time colored output of everything happening!

### 4️⃣ **Check Specific Ticket**
```bash
python check_ticket.py JIRATEST-1765720
```
Shows ticket status and all comments

### 5️⃣ **Status Dashboard**
```bash
python check_status.py
```
Shows overall system status and recent activity

---

## 📊 What You'll See at Each Stage

### Stage 1: Webhook Received ⚡
**In Terminal:**
```
127.0.0.1 - - [03/Oct/2025 10:41:40] "POST /webhook/jira" 200
```
✅ This means Jira sent the webhook successfully

### Stage 2: Processing Started 🎯
**In Terminal:**
```
INFO - Processing ticket: JIRATEST-123
INFO - Title: Public S3 Bucket - my-bucket
```
**In Jira:** Comment appears: "Auto-remediation process started..."

### Stage 3: AI Analysis 🤖
**In Terminal:**
```
INFO - Analyzing with OpenAI...
INFO - Remediation type: aws_s3_security
INFO - Solution: Block public access and set bucket to private
```

### Stage 4: Executing Fix ⚙️
**In Terminal:**
```
INFO - Remediating S3 bucket: my-bucket
INFO - Successfully blocked public access to bucket
INFO - Set bucket ACL to private
```

### Stage 5: Complete! ✅
**In Terminal:**
```
INFO - Adding comment to Jira...
```
**In Jira:** Final comment with results appears

---

## 🚨 Signs Something is Wrong

### ❌ No Activity After Status Change
**Check:**
```bash
# Is webhook configured correctly?
curl https://your-ngrok-url/webhook/jira

# Check webhook deliveries in Jira
Jira → Settings → System → WebHooks → Recent Deliveries
```

### ❌ Webhook Received but No Processing
**Check logs:**
```bash
tail -50 server.log | grep -i error
```

### ❌ Processing Started but Failed
**Check Jira ticket comments - error message will be there**

---

## 🎬 Live Demo - What to Expect

### **Scenario: Making S3 Bucket Private**

**Time: 0:00** - You change ticket status to "In Progress"
```
Jira: Status changed to "In Progress"
```

**Time: 0:01** - Webhook received
```
Terminal: POST /webhook/jira?triggeredByUser=... HTTP/1.1" 200
```

**Time: 0:02** - Processing starts
```
Terminal: INFO - Processing ticket: JIRATEST-123
Jira: Comment added: "🎯 Auto-remediation process started..."
```

**Time: 0:05** - OpenAI analyzing
```
Terminal: INFO - Analyzing with OpenAI...
Terminal: INFO - Remediation type: aws_s3_security
```

**Time: 0:08** - Fixing S3 bucket
```
Terminal: INFO - Remediating S3 bucket: my-bucket
Terminal: INFO - Successfully blocked public access
```

**Time: 0:10** - Complete!
```
Terminal: INFO - Adding comment to Jira
Jira: Comment added: "✅ Auto-remediation completed successfully!
                     S3 Bucket Remediation for my-bucket:
                     ✅ Blocked all public access to bucket
                     ✅ Set bucket ACL to private"
```

**Total Time: ~10 seconds** ⚡

---

## 📱 Real-Time Monitoring Commands

### **Monitor Everything**
```bash
# Terminal 1: Run the server
./start_with_webhook.sh

# Terminal 2: Watch detailed logs
./monitor_remediation.sh

# Terminal 3: Periodic status checks
watch -n 5 'python check_status.py'
```

### **Quick Checks**
```bash
# Is server running?
curl http://localhost:5000/health

# Recent logs
tail -20 server.log

# Check specific ticket
python check_ticket.py JIRATEST-123

# System status
python check_status.py
```

---

## 🎯 Testing Right Now

### **Step 1: Start Monitoring** (New Terminal)
```bash
cd /home/ayush/Desktop/auto_remediate
./monitor_remediation.sh
```

### **Step 2: Trigger Remediation**
- Go to: https://accu-knox.atlassian.net/browse/JIRATEST-1765720
- Change status to: "In Progress"

### **Step 3: Watch the Magic!**
You'll see in real-time:
1. 📥 Webhook received
2. 🎯 Processing started
3. 🔍 Analyzing...
4. ⚙️  Executing fix...
5. ✅ Success!

---

## 📊 Example Terminal Output

```
╔═══════════════════════════════════════════════════════════════╗
║          Auto-Remediation Progress Monitor                    ║
╚═══════════════════════════════════════════════════════════════╝

📊 Monitoring remediation activity...
Press Ctrl+C to stop

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📥 INFO - Webhook event: jira:issue_updated
🎯 INFO - Processing ticket: JIRATEST-1765720
▶️  INFO - Ticket JIRATEST-1765720 marked for remediation
🔍 INFO - Analyzing with OpenAI...
📋 INFO - Remediation type: aws_s3_security
⚙️  INFO - Remediating S3 bucket: sourabh-testing-bucket
✅ INFO - Successfully blocked public access
💬 INFO - Adding comment to Jira...
✅ INFO - Comment added successfully
```

---

## 🎁 Bonus: Webhook Verification

### Check in Jira Dashboard
1. Go to: **Jira → Settings ⚙️ → System → WebHooks**
2. Click on "Auto-Remediation System"
3. Scroll to **"Recent Deliveries"**
4. You'll see:
   ```
   ✅ 200 OK - 2025-10-03 10:41:40
   ✅ 200 OK - 2025-10-03 10:41:50
   ```

### What HTTP Codes Mean:
- **200** = Success! ✅
- **404** = URL not found ❌
- **500** = Server error ❌
- **Connection timeout** = Server not reachable ❌

---

## 💡 Pro Tips

1. **Keep monitor_remediation.sh running** in a separate terminal
2. **Watch Jira ticket in browser** - refresh to see comments
3. **Check webhook deliveries** in Jira to verify events are sent
4. **Look for emojis** in Jira comments (✅ = success, ❌ = failure)
5. **Use check_status.py** to see recent activity summary

---

## 🆘 Troubleshooting

### "I changed status but nothing happened"

1. **Check webhook is configured:**
   ```bash
   # Should show recent deliveries
   Jira → Settings → System → WebHooks → Auto-Remediation System
   ```

2. **Check server is running:**
   ```bash
   curl http://localhost:5000/health
   # Should return: {"status":"healthy"}
   ```

3. **Check logs for errors:**
   ```bash
   tail -50 server.log | grep -i error
   ```

4. **Verify trigger status:**
   - Status must be exactly: "In Progress" or "Remediate"
   - Check line 131 in main.py for configured statuses

---

## ✅ Summary

**To monitor remediation:**

🎯 **Easiest:** Watch Jira ticket for automated comments
📺 **Best:** Run `./monitor_remediation.sh` in separate terminal
🔍 **Detailed:** Check `server.log` or main terminal
📊 **Overview:** Run `python check_status.py`

**You'll know it's working when you see:**
- ✅ Automated comments in Jira (within 10-15 seconds)
- ✅ Terminal logs showing processing stages
- ✅ HTTP 200 responses in webhook deliveries
- ✅ Status changes in S3 console (for S3 fixes)

---

**Start monitoring now with:** `./monitor_remediation.sh` 🚀

