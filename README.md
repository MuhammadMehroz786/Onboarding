# Employee Onboarding OS Agent

**Transform employee onboarding from days to minutes.**

Automate the creation of Google Drive folders, ClickUp tasks, Airtable records, and AI-generated onboarding materials — all from a single intake form.

---

## What This System Does

When a new employee fills out the onboarding form, the system automatically:

1. **Creates Google Drive Structure** - Organized folders with training materials, SOPs, and resources
2. **Generates ClickUp Tasks** - Complete 90-day onboarding checklist with milestones
3. **Creates Airtable Record** - Centralized employee tracking with all links and data
4. **Generates AI Documents** - Personalized welcome letter, 90-day roadmap, SOPs, and culture guide
5. **Sends Notifications** - Welcome email to employee, notification to manager

**Result:** New employees feel valued and prepared from day one. HR saves 15-25 hours per hire.

---

## Features

- **Role-Based Customization** - Different templates for copywriters, designers, strategists, PMs, and account managers
- **Robust Error Handling** - Retries, logging, and admin alerts for any failures
- **Demo Mode** - Test with sample data to show clients or verify setup
- **Background Processing** - Form submits instantly, processing happens async
- **Professional UI** - Clean, branded intake form that looks enterprise-ready

---

## Quick Start

### 1. Prerequisites

- Python 3.8+
- Google Cloud account (for Drive API)
- ClickUp account
- Airtable account
- OpenAI API key
- SMTP email account (Gmail recommended)

### 2. Installation

```bash
# Clone or download this repository
cd Onboarding

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env
```

**Required Configuration:**

```env
# Google Drive
GOOGLE_DRIVE_CREDENTIALS_FILE=credentials.json
GOOGLE_DRIVE_PARENT_FOLDER_ID=your-folder-id

# ClickUp
CLICKUP_API_TOKEN=pk_xxx
CLICKUP_TEAM_ID=xxx
CLICKUP_SPACE_ID=xxx

# Airtable
AIRTABLE_API_KEY=keyXXX
AIRTABLE_BASE_ID=appXXX
AIRTABLE_TABLE_NAME=Employees

# OpenAI
OPENAI_API_KEY=sk-xxx

# Email
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
NOTIFICATION_EMAIL=hr@youragency.com

# Branding
AGENCY_NAME=Your Agency Name
```

### 4. Google Drive Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project
3. Enable Google Drive API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download credentials as `credentials.json` and place in project root
6. First run will open browser for authentication

### 5. ClickUp Setup

1. Get your API token from ClickUp Settings > Apps
2. Find your Team ID and Space ID from ClickUp URLs
3. Add to `.env`

### 6. Airtable Setup

1. Create a base called "Employees"
2. Add these fields:
   - Full Name (Single line text)
   - Email (Email)
   - Role (Single select)
   - Department (Single line text)
   - Start Date (Date)
   - Manager (Single line text)
   - Onboarding ID (Single line text)
   - Status (Single select)
   - Drive Folder (URL)
   - ClickUp List (Single line text)
3. Get your API key and Base ID
4. Add to `.env`

### 7. Run the Application

```bash
# Activate virtual environment
source venv/bin/activate

# Run Flask app
python app.py
```

Visit `http://localhost:5000` to see the intake form.

---

## Testing with Demo Mode

Test the full system without real employee data:

```bash
curl -X POST http://localhost:5000/demo
```

This creates a complete onboarding workflow for "Jane Smith" (demo copywriter).

---

## How to Use

### For HR/Admins

1. Send new hire the onboarding link: `http://yourdomain.com/onboard`
2. They fill out the form (5 minutes)
3. System creates everything automatically (10-15 minutes)
4. Employee receives welcome email with all links
5. Manager receives notification with action items

### For Employees

1. Click onboarding link from HR
2. Fill out simple form with role, start date, etc.
3. Submit and wait for email
4. Receive welcome email with Drive folder, tasks, and roadmap
5. Start exploring materials before day one

---

## Architecture

```
┌─────────────────┐
│  Intake Form    │
│  (HTML/CSS/JS)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Flask API      │
│  (app.py)       │
└────────┬────────┘
         │
         ├──────────────┐
         │              │
         ▼              ▼
┌──────────────┐  ┌──────────────┐
│  Background  │  │  Validation  │
│  Thread      │  │  & Logging   │
└──────┬───────┘  └──────────────┘
       │
       ├─────────────┬─────────────┬─────────────┬─────────────┐
       ▼             ▼             ▼             ▼             ▼
┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│  Google  │  │ ClickUp  │  │ Airtable │  │    AI    │  │  Email   │
│  Drive   │  │   API    │  │   API    │  │ Generator│  │  Notify  │
└──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘
```

---

## Customization

### Add New Roles

Edit `app.py`:

```python
ROLE_CONFIGS = {
    'your_new_role': {
        'folder_templates': ['Custom Folder 1', 'Custom Folder 2'],
        'default_tasks': ['Task 1', 'Task 2', 'Task 3']
    }
}
```

### Customize AI Prompts

Edit `services/ai_generator.py` to adjust tone, length, or content of generated documents.

### Modify Email Templates

Edit `services/notifications.py` to change email design and content.

---

## Troubleshooting

### Google Drive Authentication Issues

```bash
# Delete existing token and re-authenticate
rm token.json
python app.py
```

### ClickUp Tasks Not Creating

- Verify API token has write permissions
- Check Team ID and Space ID are correct
- Review logs in `logs/` folder

### Emails Not Sending

- Use app-specific password for Gmail (not regular password)
- Enable "Less secure app access" or use OAuth2
- Check SMTP settings match your provider

### AI Content Generation Failing

- Verify OpenAI API key is valid and has credits
- Check rate limits
- Review `logs/` for specific errors

---

## Deployment

### Production Checklist

- [ ] Set `FLASK_ENV=production` in `.env`
- [ ] Use strong `SECRET_KEY`
- [ ] Set up proper web server (Gunicorn + Nginx)
- [ ] Enable HTTPS
- [ ] Configure firewall
- [ ] Set up proper logging and monitoring
- [ ] Use environment variables (not `.env` file)
- [ ] Implement proper authentication if exposing publicly
- [ ] Set up database for job queue (replace threading with Celery/Redis)

### Deploy to Heroku (Example)

```bash
# Add Procfile
echo "web: gunicorn app:app" > Procfile

# Add to requirements.txt
echo "gunicorn==21.2.0" >> requirements.txt

# Deploy
heroku create your-app-name
git push heroku main
heroku config:set FLASK_ENV=production
# Set all other environment variables via Heroku dashboard
```

---

## Security Notes

- **Never commit** `.env`, `credentials.json`, or `token.json` to version control
- Use environment variables in production
- Implement authentication for public deployments
- Review Google Drive sharing permissions
- Use least-privilege API tokens

---

## Support

- Check logs in `logs/` directory for detailed error messages
- Review the Setup Guide (SETUP_GUIDE.md) for step-by-step screenshots
- Common errors and solutions are documented in troubleshooting section

---

## Success Metrics

After implementation, you should see:

- **Time Saved:** 15-25 hours per new employee
- **Automation Rate:** 95%+ of onboarding tasks automated
- **Employee Satisfaction:** Faster, more professional onboarding experience
- **Consistency:** Every employee gets same high-quality setup
- **Scalability:** Onboard 1 or 100 employees with same effort

---

## What's Next?

1. **Test** with demo mode
2. **Onboard** your first real employee
3. **Customize** templates to match your brand
4. **Scale** to your entire organization

---

Built with Flask, Google Drive API, ClickUp API, Airtable API, and OpenAI.

For a marketing agency that values speed, professionalism, and scalability.
