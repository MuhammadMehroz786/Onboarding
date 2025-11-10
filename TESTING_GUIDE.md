# Testing Guide

This guide will help you test the Employee Onboarding System to ensure everything is connected and working properly.

---

## Pre-Flight Checks

### 1. Quick Configuration Check

```bash
python check_config.py
```

**What it checks:**
- ✅ .env file exists
- ✅ Critical environment variables are set
- ✅ Google credentials file exists
- ⚠️  Warns about optional settings

**Expected output:**
```
✅ Basic configuration looks good!
```

---

### 2. Detailed Validation

```bash
python validate_setup.py
```

**What it checks:**
- File structure
- Environment variables
- Google Drive connection
- ClickUp connection
- Airtable connection
- OpenAI API
- Email configuration

**Expected output:**
```
✓ READY TO RUN
```

**If you see errors:**
- Read the error messages carefully
- Check SETUP_GUIDE.md for solutions
- Verify your API credentials

---

### 3. Quick Connection Test

```bash
python test_connections.py
```

**What it tests:**
- Quick connection to each API
- Shows team/table names
- Validates credentials

**Expected output:**
```
1️⃣  Google Drive... ✅ Connected
2️⃣  ClickUp... ✅ Connected (Team: Your Team)
3️⃣  Airtable... ✅ Connected (Table: Employees)
4️⃣  OpenAI... ✅ API Key Valid
5️⃣  Email... ✅ Configured (you@example.com)

📊 Results: 4/4 services connected
✅ All critical services are working!
```

---

## Application Testing

### 1. Start the Application

```bash
./run.sh
# or
python app.py
```

**Expected output:**
```
Checking configuration...
✅ Basic configuration looks good!

Starting Flask application...
==================================
 * Running on http://0.0.0.0:5000
```

---

### 2. Test the Web Interface

Open browser to: `http://localhost:5000`

**What to check:**
- ✅ Form loads properly
- ✅ Your agency name appears in header
- ✅ All role options show (Copywriter, Designer, etc.)
- ✅ Form fields are responsive
- ✅ Styling looks professional

**Try filling out the form:**
- Enter test data
- Use your real email
- Submit the form

**Expected result:**
- Confirmation screen appears
- Onboarding ID displayed
- Message says "email within 15 minutes"

---

### 3. Test Health Endpoints

#### Basic Health Check
```bash
curl http://localhost:5000/health
```

**Expected output:**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-10T12:34:56.789"
}
```

#### Detailed Health Check
```bash
curl http://localhost:5000/health/detailed
```

**Expected output:**
```json
{
  "timestamp": "2025-01-10T12:34:56.789",
  "overall_status": "healthy",
  "services": {
    "google_drive": {
      "status": "healthy",
      "message": "Connected successfully"
    },
    "clickup": {
      "status": "healthy",
      "message": "Connected successfully"
    },
    "airtable": {
      "status": "healthy",
      "message": "Connected successfully"
    },
    "openai": {
      "status": "healthy",
      "message": "API key configured"
    },
    "email": {
      "status": "healthy",
      "message": "SMTP configured"
    }
  }
}
```

**If a service is unhealthy:**
- Check the error message
- Verify credentials for that service
- Review logs in `logs/` folder

---

### 4. Test Demo Mode

```bash
curl -X POST http://localhost:5000/demo
```

**Expected output:**
```json
{
  "success": true,
  "message": "Demo onboarding initiated!",
  "onboarding_id": "DEMO-20250110123456"
}
```

**Wait 2-3 minutes, then check:**

1. **Google Drive**
   - Go to your parent folder
   - Look for "Jane_Smith_2025" folder
   - Should have 5 subfolders
   - Should contain AI-generated docs

2. **ClickUp**
   - Go to your onboarding space
   - Look for "Jane Smith - Onboarding" folder
   - Should have task list with 15+ tasks
   - Tasks should span 90 days

3. **Airtable**
   - Open your Employees table
   - Look for Jane Smith record
   - All fields should be populated
   - Links should work

4. **Logs**
   ```bash
   tail -f logs/onboarding_*.log
   ```
   - Should show successful completion
   - No error messages

---

## End-to-End Testing

### Real Employee Onboarding Test

1. **Fill out the form** at `http://localhost:5000`
   - Use real data
   - Use your own email address
   - Submit

2. **Check logs immediately**
   ```bash
   tail -f logs/onboarding_*.log
   ```
   - Should show onboarding ID
   - Should show each step starting

3. **Wait 10-15 minutes**

4. **Check your email**
   - Should receive welcome email
   - Email should have:
     - Professional formatting
     - Links to Drive folder
     - Start date
     - Next steps

5. **Verify all resources created**
   - Google Drive folder exists and is organized
   - ClickUp tasks created with correct dates
   - Airtable record complete
   - AI documents are readable and relevant

6. **Test links in email**
   - Drive link works
   - Folders are accessible
   - Documents open properly

---

## Role-Specific Testing

Test each role to verify custom templates:

### Copywriter
```bash
curl -X POST http://localhost:5000/onboard \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test Copywriter",
    "email": "test@example.com",
    "role": "copywriter",
    "department": "Content",
    "start_date": "2025-02-01",
    "manager_name": "Test Manager"
  }'
```

**Check for:**
- Client Briefs folder
- Copy Samples folder
- Brand Guidelines folder
- Writing-specific tasks

### Designer
Change `"role": "designer"` and verify:
- Design Assets folder
- Brand Kits folder
- Adobe CC setup task

### Test all 5 roles similarly

---

## Performance Testing

### 1. Check Processing Time

From logs, measure time between:
- "Starting onboarding" message
- "Onboarding completed successfully" message

**Target:** < 3 minutes for full workflow

### 2. Concurrent Submissions

Submit multiple forms quickly:
```bash
# Submit 3 onboardings
for i in {1..3}; do
  curl -X POST http://localhost:5000/onboard \
    -H "Content-Type: application/json" \
    -d "{\"full_name\":\"Test User $i\",\"email\":\"test$i@example.com\",\"role\":\"copywriter\",\"department\":\"Content\",\"start_date\":\"2025-02-01\",\"manager_name\":\"Manager\"}"
done
```

**Check:**
- All complete successfully
- No conflicts in folder/task creation
- All emails sent

---

## Error Testing

### 1. Invalid Form Data

```bash
curl -X POST http://localhost:5000/onboard \
  -H "Content-Type: application/json" \
  -d '{"full_name":"","email":"invalid-email"}'
```

**Expected:**
- Returns 400 error
- Shows validation errors
- Doesn't start onboarding

### 2. API Failures

Temporarily break one API (wrong credential) and test:
- Onboarding continues with other services
- Error is logged
- Admin notification sent (if configured)
- Partial success recorded

---

## Troubleshooting Tests

### If Google Drive fails:
```bash
# Delete token and re-authenticate
rm token.json
python app.py
# Browser will open for auth
```

### If ClickUp fails:
```bash
# Verify token
curl https://api.clickup.com/api/v2/team \
  -H "Authorization: YOUR_TOKEN_HERE"
```

### If Airtable fails:
```bash
# Check table structure
python -c "from services.airtable_service import AirtableService; s = AirtableService(); print(s.table.all(max_records=1))"
```

### If OpenAI fails:
```bash
# Check credits
# Visit: https://platform.openai.com/usage
```

---

## Success Criteria

All tests should show:
- ✅ Configuration validated
- ✅ All APIs connected
- ✅ Form submits successfully
- ✅ Background processing completes
- ✅ All resources created correctly
- ✅ Emails delivered
- ✅ Logs show no errors
- ✅ Processing time < 3 minutes

---

## Common Issues & Solutions

### "credentials.json not found"
```bash
# Download from Google Cloud Console
# Place in project root
ls -la credentials.json
```

### "CLICKUP_API_TOKEN not found"
```bash
# Check .env file
grep CLICKUP .env
# Should show your token
```

### "Invalid Airtable base"
```bash
# Verify base ID
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('AIRTABLE_BASE_ID'))"
```

### "No emails sending"
```bash
# For Gmail, use App Password
# Settings → Security → 2FA → App Passwords
# Update SMTP_PASSWORD in .env
```

---

## Automated Testing Script

Create `run_all_tests.sh`:

```bash
#!/bin/bash
echo "🧪 Running All Tests..."
echo ""

echo "1. Configuration Check"
python check_config.py || exit 1

echo "2. Connection Test"
python test_connections.py || exit 1

echo "3. Health Check"
curl -s http://localhost:5000/health/detailed | grep "healthy" || echo "App not running"

echo "4. Demo Mode"
curl -X POST http://localhost:5000/demo

echo ""
echo "✅ All tests complete!"
echo "Check logs for details: tail -f logs/*.log"
```

---

## Next Steps

Once all tests pass:
1. ✅ Onboard a real employee
2. ✅ Customize templates and branding
3. ✅ Train your team
4. ✅ Deploy to production
5. ✅ Set up monitoring

---

**Need Help?**

- Check logs: `tail -f logs/*.log`
- Run detailed validation: `python validate_setup.py`
- Review SETUP_GUIDE.md
- Check API status pages
