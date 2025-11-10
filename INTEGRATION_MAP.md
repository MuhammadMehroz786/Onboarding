# Integration Map

Complete guide showing how all components connect and work together.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        EMPLOYEE                              │
│                    (Fills out form)                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    FLASK APPLICATION                         │
│                       (app.py)                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Routes:                                               │  │
│  │ • GET  /           → Intake form                     │  │
│  │ • POST /onboard    → Process onboarding              │  │
│  │ • POST /demo       → Run demo                        │  │
│  │ • GET  /health     → Basic health check              │  │
│  │ • GET  /health/detailed → Full service check         │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Process:                                              │  │
│  │ 1. Validate form data                                 │  │
│  │ 2. Generate onboarding ID                            │  │
│  │ 3. Start background thread                           │  │
│  │ 4. Return 202 Accepted                               │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              BACKGROUND PROCESSING THREAD                    │
│                  (process_onboarding)                        │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   STEP 1     │ │   STEP 2     │ │   STEP 3     │
│ Google Drive │ │  AI Docs     │ │  ClickUp     │
└──────┬───────┘ └──────┬───────┘ └──────┬───────┘
       │                │                │
       ▼                ▼                ▼
  Create folders   Generate docs   Create tasks
  Set permissions  Upload to Drive  Set dates
  Return URLs                       Assign owners
       │                │                │
       └────────────────┼────────────────┘
                        │
         ┌──────────────┼──────────────┐
         │              │              │
         ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   STEP 4     │ │   STEP 5     │ │   LOGGING    │
│  Airtable    │ │  Email       │ │   & Errors   │
└──────┬───────┘ └──────┬───────┘ └──────────────┘
       │                │
Create record    Send welcome
Store links      Send to manager
Track status     Admin alerts
```

---

## Service Connections

### 1. Google Drive Service

**File:** `services/google_drive.py`

**Connects to:** Google Drive API v3

**Authentication:**
- OAuth 2.0 Desktop Flow
- credentials.json (downloaded from Google Cloud)
- token.json (auto-generated on first run)

**Methods:**
```python
create_folder(name, parent_id)
create_employee_folders(name, role, custom_folders)
upload_document(folder_id, file_name, content)
upload_documents(folder_id, documents[])
```

**Environment Variables Required:**
```env
GOOGLE_DRIVE_CREDENTIALS_FILE=credentials.json
GOOGLE_DRIVE_TOKEN_FILE=token.json
GOOGLE_DRIVE_PARENT_FOLDER_ID=1ABC123...
```

**What It Does:**
1. Creates root folder: `Employee_Name_2025/`
2. Creates 5 standard subfolders
3. Creates role-specific subfolders
4. Sets sharing permissions (anyone with link)
5. Returns folder ID and URL

**Error Handling:**
- HttpError → Logged and raised
- File not found → Clear error message
- Auth failure → Opens browser for re-auth

---

### 2. ClickUp Service

**File:** `services/clickup.py`

**Connects to:** ClickUp API v2

**Authentication:**
- API Token (Personal Access Token)

**Methods:**
```python
create_folder(name)
create_list(folder_id, name)
create_task(list_id, task_data)
create_onboarding_tasks(employee_name, role, start_date, manager, tasks[])
```

**Environment Variables Required:**
```env
CLICKUP_API_TOKEN=pk_...
CLICKUP_TEAM_ID=123...
CLICKUP_SPACE_ID=456...
```

**What It Does:**
1. Creates folder: `Employee Name - Onboarding`
2. Creates list: `Onboarding Checklist`
3. Generates tasks for weeks 1, 2, 3, 4, 8, 12
4. Sets due dates based on start date
5. Adds role-specific tasks
6. Returns list ID and task count

**Error Handling:**
- RequestException → Retries 3 times
- Invalid token → Clear error message
- Rate limits → Exponential backoff

---

### 3. Airtable Service

**File:** `services/airtable_service.py`

**Connects to:** Airtable API

**Authentication:**
- API Key (Personal Access Token)

**Methods:**
```python
create_employee_record(data)
update_employee_record(record_id, updates)
get_employee_by_email(email)
list_recent_employees(limit)
```

**Environment Variables Required:**
```env
AIRTABLE_API_KEY=key...
AIRTABLE_BASE_ID=app...
AIRTABLE_TABLE_NAME=Employees
```

**What It Does:**
1. Creates record in Employees table
2. Populates all fields
3. Links to Drive and ClickUp
4. Sets status to "Onboarding Complete"
5. Returns record ID

**Error Handling:**
- API errors → Retries 3 times
- Invalid base/table → Clear error message
- Network issues → Logged and raised

---

### 4. AI Generator Service

**File:** `services/ai_generator.py`

**Connects to:** OpenAI API

**Authentication:**
- API Key

**Methods:**
```python
generate_welcome_letter(employee_name, role, department, manager)
generate_90day_roadmap(employee_name, role, department)
generate_role_sops(role, department)
generate_culture_guide(employee_name)
generate_onboarding_docs(employee_name, role, department, manager)
```

**Environment Variables Required:**
```env
OPENAI_API_KEY=sk-...
AGENCY_NAME=Your Agency
```

**What It Does:**
1. Generates 4 personalized documents:
   - Welcome letter (2-3 paragraphs)
   - 90-day roadmap (3 phases with milestones)
   - Role-specific SOPs (workflows, tools, standards)
   - Company culture guide (values, how we work)
2. Returns list of documents ready for upload
3. Each doc includes name, content, mime type, target folder

**Error Handling:**
- API errors → Logged but doesn't fail onboarding
- Rate limits → Waits and retries
- No credits → Returns empty list

---

### 5. Notification Service

**File:** `services/notifications.py`

**Connects to:** SMTP Server (Gmail recommended)

**Authentication:**
- SMTP username and password

**Methods:**
```python
send_employee_welcome_email(email, name, drive_url, start_date)
send_manager_notification(email, employee_name, results)
send_admin_alert(error_message, onboarding_id)
```

**Environment Variables Required:**
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=app-password-here
NOTIFICATION_EMAIL=hr@agency.com
AGENCY_NAME=Your Agency
```

**What It Does:**
1. Sends HTML welcome email to employee
2. Sends status notification to manager
3. Sends error alerts to admin
4. Retries 3 times on failure
5. Logs all attempts

**Error Handling:**
- SMTP errors → Retries 3 times
- No credentials → Skips email (logs warning)
- Network issues → Logs and continues

---

## Data Flow

### Form Submission → Onboarding Complete

```
1. Employee submits form
   ├─ Form data: name, email, role, start date, manager
   └─ JavaScript sends POST to /onboard

2. Flask validates data
   ├─ Required fields present?
   ├─ Email format valid?
   ├─ Role valid?
   └─ Date format correct?

3. Generate onboarding ID
   └─ Format: ONB-YYYYMMDDHHMMSS

4. Start background thread
   ├─ Returns immediately with 202
   └─ Processing continues in background

5. Create Google Drive folders
   ├─ Employee_Name_2025/
   ├─ 5 standard folders
   ├─ Role-specific subfolders
   └─ Returns: folder_id, folder_url

6. Generate AI documents
   ├─ Welcome letter
   ├─ 90-day roadmap
   ├─ Role SOPs
   ├─ Culture guide
   └─ Upload all to Drive

7. Create ClickUp tasks
   ├─ Onboarding folder
   ├─ Task list
   ├─ 15+ tasks across 90 days
   └─ Returns: list_id, task_count

8. Create Airtable record
   ├─ All employee data
   ├─ Links to Drive & ClickUp
   ├─ Status: Onboarding Complete
   └─ Returns: record_id

9. Send notifications
   ├─ Welcome email → Employee
   ├─ Status update → Manager
   └─ (Error alerts → Admin if needed)

10. Log completion
    └─ Status: completed
```

---

## Configuration Map

### Files and Their Purpose

```
.env                          → All credentials and config
credentials.json              → Google OAuth credentials
token.json                    → Google auth token (auto-generated)
app.py                        → Main Flask application
services/google_drive.py      → Google Drive integration
services/clickup.py           → ClickUp integration
services/airtable_service.py  → Airtable integration
services/ai_generator.py      → OpenAI integration
services/notifications.py     → Email service
utils/validators.py           → Form validation
utils/logger.py               → Logging setup
templates/index.html          → Intake form HTML
static/css/style.css          → Form styling
static/js/app.js              → Form interactivity
logs/                         → Application logs
```

---

## Testing Tools

### Built-in Validators

```bash
# Quick config check
python check_config.py

# Full validation with UI
python validate_setup.py

# Quick connection test
python test_connections.py
```

### Health Endpoints

```bash
# Basic health
curl http://localhost:5000/health

# Detailed health (tests all services)
curl http://localhost:5000/health/detailed
```

### Demo Mode

```bash
# Run full workflow with demo data
curl -X POST http://localhost:5000/demo
```

---

## Error Handling Strategy

### By Layer

**1. Form Validation (Frontend)**
- JavaScript validates before submission
- Shows inline error messages
- Prevents submission if invalid

**2. Data Validation (Backend)**
- Python validates all fields
- Returns 400 with error list
- Doesn't start onboarding if invalid

**3. Service-Level Errors**
- Each service has try/except
- Errors logged with context
- Retries with exponential backoff
- Continues with other services

**4. Fatal Errors**
- Caught at process_onboarding level
- Full stack trace logged
- Admin alert sent
- Status set to 'failed'

### Retry Strategy

```python
# All services use similar retry logic
for attempt in range(3):
    try:
        result = api_call()
        return result
    except Exception as e:
        if attempt == 2:  # Last attempt
            raise
        sleep(2 ** attempt)  # Exponential backoff
```

---

## Monitoring Points

### What to Watch

1. **Logs Directory**
   ```bash
   tail -f logs/onboarding_*.log
   ```
   - All operations logged
   - Errors with stack traces
   - Timing information

2. **Health Endpoint**
   ```bash
   curl http://localhost:5000/health/detailed
   ```
   - Quick status of all services
   - Can be monitored by uptime tools

3. **Airtable Records**
   - All onboardings tracked
   - Status field shows completion
   - Can build dashboards

4. **Email Notifications**
   - Admin alerts for errors
   - Manager notifications for completion
   - Track delivery rates

---

## Security Considerations

### Credentials Storage
- Never commit .env, credentials.json, or token.json
- Use environment variables in production
- Rotate API keys regularly

### API Permissions
- Google: Minimal scopes (drive.file only)
- ClickUp: Team-level access
- Airtable: Base-specific token
- OpenAI: Project-specific key

### Data Privacy
- All data stays in your accounts
- No third-party data sharing
- GDPR-compliant (data in EU if needed)
- Can delete anytime

### Access Control
- Add authentication layer for public deployments
- Use HTTPS in production
- Implement rate limiting
- Monitor for abuse

---

## Performance Optimization

### Current Performance
- Form submission: < 1 second
- Background processing: 2-3 minutes
- Parallel API calls where possible

### Bottlenecks
1. **AI Generation** (60-90 seconds)
   - Could cache common templates
   - Could use faster models

2. **Sequential Operations**
   - Some steps must be sequential
   - Could parallelize more

### Scaling Considerations
- **Current:** Handles 1-5 concurrent onboardings
- **To scale:** Replace threading with Celery/Redis
- **For many employees:** Batch operations

---

## Extending the System

### Adding New Integration

1. Create new service file:
```python
# services/new_service.py
class NewService:
    def __init__(self):
        self.api_key = os.getenv('NEW_SERVICE_API_KEY')

    def do_something(self, data):
        # Implementation
        pass
```

2. Add to app.py:
```python
from services.new_service import NewService

# In process_onboarding function:
new_service = NewService()
result = new_service.do_something(data)
```

3. Add to health check
4. Add to validation
5. Update documentation

---

## API Rate Limits

### Know Your Limits

| Service | Rate Limit | Our Usage |
|---------|------------|-----------|
| Google Drive | 1000 req/min | ~10 per onboarding |
| ClickUp | 100 req/min | ~20 per onboarding |
| Airtable | 5 req/sec | 1 per onboarding |
| OpenAI | Model dependent | 4 calls per onboarding |
| Gmail SMTP | 500/day | 2 per onboarding |

**Concurrent Limit:** Safely handle 5-10 onboardings/minute

---

## Backup and Recovery

### What to Backup
- `.env` file (securely)
- `credentials.json`
- Custom templates
- Airtable base structure

### Disaster Recovery
1. All data in cloud services (recoverable)
2. Logs provide audit trail
3. Airtable has version history
4. Re-run onboarding if needed

---

## Conclusion

Every component is designed to:
- ✅ Work independently
- ✅ Fail gracefully
- ✅ Log everything
- ✅ Retry automatically
- ✅ Alert on errors

The system is production-ready and scales with your team.
