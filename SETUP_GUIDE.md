# Employee Onboarding System - Setup Guide

This guide will walk you through setting up the Employee Onboarding OS Agent from scratch.

**Time to Complete:** 30-45 minutes
**Skill Level:** Intermediate (no coding required, but API familiarity helpful)

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Google Drive Setup](#google-drive-setup)
3. [ClickUp Setup](#clickup-setup)
4. [Airtable Setup](#airtable-setup)
5. [OpenAI Setup](#openai-setup)
6. [Email Configuration](#email-configuration)
7. [Application Setup](#application-setup)
8. [Testing](#testing)
9. [Common Issues](#common-issues)

---

## Prerequisites

Before starting, make sure you have:

- [ ] Python 3.8 or higher installed
- [ ] A Google account with Google Drive access
- [ ] A ClickUp account (free tier works)
- [ ] An Airtable account (free tier works)
- [ ] An OpenAI API account with credits
- [ ] A Gmail account (or other SMTP email service)

---

## Google Drive Setup

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Click "Select a Project" → "New Project"
3. Name it "Employee Onboarding" → Click "Create"
4. Wait for project creation (10-15 seconds)

### Step 2: Enable Google Drive API

1. In the left sidebar, go to "APIs & Services" → "Library"
2. Search for "Google Drive API"
3. Click on it → Click "Enable"
4. Wait for API to enable

### Step 3: Create OAuth Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted to configure consent screen:
   - Click "Configure Consent Screen"
   - Select "External" → Click "Create"
   - Fill in app name (e.g., "Employee Onboarding")
   - Add your email as support email
   - Click "Save and Continue" through all steps
4. Back to "Create OAuth client ID":
   - Application type: "Desktop app"
   - Name: "Onboarding Desktop Client"
   - Click "Create"
5. Download the JSON file
6. Rename it to `credentials.json`
7. Place it in your project root folder

### Step 4: Create Parent Folder

1. Go to [Google Drive](https://drive.google.com)
2. Create a folder called "Employee Onboarding"
3. Open the folder and copy the folder ID from the URL
   - URL looks like: `https://drive.google.com/drive/folders/1ABC123xyz...`
   - The ID is the part after `/folders/`
4. Save this ID for later

---

## ClickUp Setup

### Step 1: Get API Token

1. Log into [ClickUp](https://app.clickup.com)
2. Click your profile icon (bottom left)
3. Go to "Settings" → "Apps"
4. Click "Generate" under API Token
5. Copy the token (starts with `pk_`)
6. Save it securely

### Step 2: Get Team ID

1. In ClickUp, click on any workspace
2. Look at the URL: `https://app.clickup.com/TEAMID/...`
3. Copy the Team ID (usually a number)
4. Save for later

### Step 3: Create Onboarding Space

1. In ClickUp sidebar, click "+" next to Spaces
2. Name it "Employee Onboarding"
3. Click the space, copy the Space ID from URL
4. Save for later

---

## Airtable Setup

### Step 1: Create Base

1. Log into [Airtable](https://airtable.com)
2. Click "Add a base" → "Start from scratch"
3. Name it "Employee Directory"
4. Rename the default table to "Employees"

### Step 2: Configure Fields

Delete the default fields and create these:

| Field Name       | Field Type        | Options                                    |
|------------------|-------------------|--------------------------------------------|
| Full Name        | Single line text  | -                                          |
| Email            | Email             | -                                          |
| Role             | Single select     | Copywriter, Designer, Strategist, PM, AM   |
| Department       | Single line text  | -                                          |
| Start Date       | Date              | -                                          |
| Manager          | Single line text  | -                                          |
| Onboarding ID    | Single line text  | -                                          |
| Status           | Single select     | Pending, In Progress, Complete             |
| Drive Folder     | URL               | -                                          |
| ClickUp List     | Single line text  | -                                          |

### Step 3: Get API Credentials

1. Click your profile icon → "Account"
2. Go to "API" section
3. Click "Generate API key"
4. Copy the key (starts with `key`)
5. Go back to your base
6. Click "Help" → "API documentation"
7. Copy the Base ID from the URL or intro text (starts with `app`)

---

## OpenAI Setup

1. Go to [OpenAI Platform](https://platform.openai.com)
2. Create an account or sign in
3. Go to "API keys" section
4. Click "Create new secret key"
5. Name it "Employee Onboarding"
6. Copy the key (starts with `sk-`)
7. **Important:** Add credits to your account (Settings → Billing)

---

## Email Configuration

### For Gmail:

1. Enable 2-factor authentication on your Google account
2. Go to [App Passwords](https://myaccount.google.com/apppasswords)
3. Generate an app password for "Mail"
4. Copy the 16-character password
5. Use this password (not your regular Gmail password)

### For Other SMTP Providers:

Get your SMTP settings:
- Host (e.g., smtp.mailgun.org)
- Port (usually 587)
- Username
- Password

---

## Application Setup

### Step 1: Install Python Dependencies

```bash
cd Onboarding
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` with your credentials:
```bash
nano .env  # or use any text editor
```

3. Fill in all the values you saved earlier:

```env
# Flask
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-random-secret-key-here

# Google Drive
GOOGLE_DRIVE_CREDENTIALS_FILE=credentials.json
GOOGLE_DRIVE_TOKEN_FILE=token.json
GOOGLE_DRIVE_PARENT_FOLDER_ID=YOUR_FOLDER_ID_HERE

# ClickUp
CLICKUP_API_TOKEN=pk_YOUR_TOKEN_HERE
CLICKUP_TEAM_ID=YOUR_TEAM_ID
CLICKUP_SPACE_ID=YOUR_SPACE_ID

# Airtable
AIRTABLE_API_KEY=keyYOUR_KEY_HERE
AIRTABLE_BASE_ID=appYOUR_BASE_ID
AIRTABLE_TABLE_NAME=Employees

# OpenAI
OPENAI_API_KEY=sk-YOUR_KEY_HERE

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password-here
NOTIFICATION_EMAIL=hr@youragency.com

# Branding
AGENCY_NAME=Your Agency Name
AGENCY_LOGO_URL=https://youragency.com/logo.png
AGENCY_WEBSITE=https://youragency.com
```

4. Save the file

### Step 3: First Run - Authenticate Google Drive

```bash
python app.py
```

On first run:
1. A browser window will open
2. Sign in to Google
3. Grant permissions to the app
4. Browser will show "The authentication flow has completed"
5. Close browser and return to terminal
6. You should see "Running on http://127.0.0.1:5000"

---

## Testing

### Test 1: Access the Form

1. Open browser to `http://localhost:5000`
2. You should see the onboarding form
3. Verify your agency name appears in the header

### Test 2: Run Demo Mode

```bash
# In a new terminal
curl -X POST http://localhost:5000/demo
```

Expected result:
```json
{
  "success": true,
  "message": "Demo onboarding initiated!",
  "onboarding_id": "DEMO-20250110123456"
}
```

### Test 3: Verify Integrations

After demo run completes (wait 2-3 minutes), check:

**Google Drive:**
- Go to your "Employee Onboarding" folder
- You should see "Jane_Smith_2025" folder
- Inside: 5 subfolders with AI-generated documents

**ClickUp:**
- Check your "Employee Onboarding" space
- You should see "Jane Smith - Onboarding" folder
- Inside: Tasks organized by week

**Airtable:**
- Open your "Employees" table
- You should see a record for Jane Smith
- All fields populated with links

**Email:**
- Check your inbox for welcome email (sent to demo email)
- Check manager notification email

### Test 4: Real Onboarding

1. Fill out the form at `http://localhost:5000`
2. Use your real email
3. Submit
4. Wait for confirmation screen
5. Check your email within 15 minutes
6. Verify all resources created

---

## Common Issues

### Issue: "credentials.json not found"

**Solution:**
- Make sure you downloaded OAuth credentials from Google Cloud
- Renamed file to exactly `credentials.json`
- Placed in project root (same folder as app.py)

### Issue: "CLICKUP_API_TOKEN not found"

**Solution:**
- Check `.env` file exists and has the token
- Make sure there are no spaces around the `=` sign
- Token should start with `pk_`

### Issue: "Invalid Airtable base ID"

**Solution:**
- Base ID should start with `app`
- Make sure table name matches exactly (case-sensitive)
- Check API key is valid

### Issue: "OpenAI rate limit exceeded"

**Solution:**
- Add credits to your OpenAI account
- Wait a few minutes and try again
- Check your usage at platform.openai.com

### Issue: "Email not sending"

**Solution:**
- For Gmail, use App Password, not regular password
- Enable 2-factor authentication first
- Check SMTP settings are correct
- Test with: `telnet smtp.gmail.com 587`

### Issue: "Google Drive folders not creating"

**Solution:**
- Delete `token.json` and re-authenticate
- Check parent folder ID is correct
- Make sure Google Drive API is enabled
- Check folder permissions

### Issue: "Background processing not working"

**Solution:**
- Check logs in `logs/` folder
- Look for specific error messages
- Each service logs its own errors
- Run with debug: `FLASK_ENV=development python app.py`

---

## Next Steps

1. ✅ Customize role configurations in `app.py`
2. ✅ Adjust AI prompts in `services/ai_generator.py`
3. ✅ Modify email templates in `services/notifications.py`
4. ✅ Add your agency branding to templates
5. ✅ Test with 2-3 real employees
6. ✅ Deploy to production

---

## Getting Help

If you're stuck:

1. Check the logs: `tail -f logs/*.log`
2. Review error messages carefully
3. Google the specific error
4. Check API documentation:
   - [Google Drive API](https://developers.google.com/drive)
   - [ClickUp API](https://clickup.com/api)
   - [Airtable API](https://airtable.com/api)
   - [OpenAI API](https://platform.openai.com/docs)

---

**Congratulations!** Your Employee Onboarding OS Agent is ready to use.

Every new hire will now get a professional, organized onboarding experience in minutes instead of days.
