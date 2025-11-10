# Quick Reference Card

## 🚀 Getting Started

```bash
# One-time setup
./run.sh

# Or manually:
source venv/bin/activate
python app.py
```

**URL:** http://localhost:5000

---

## 📋 Essential Commands

### Run Application
```bash
./run.sh
# or
python app.py
```

### Test Demo Mode
```bash
curl -X POST http://localhost:5000/demo
```

### View Logs
```bash
tail -f logs/onboarding_*.log
```

### Reset Google Auth
```bash
rm token.json
python app.py
```

---

## 🔑 Required Environment Variables

```env
# Google Drive
GOOGLE_DRIVE_PARENT_FOLDER_ID=1ABC...

# ClickUp
CLICKUP_API_TOKEN=pk_...
CLICKUP_TEAM_ID=123...
CLICKUP_SPACE_ID=456...

# Airtable
AIRTABLE_API_KEY=key...
AIRTABLE_BASE_ID=app...

# OpenAI
OPENAI_API_KEY=sk-...

# Email
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=app-password-here

# Branding
AGENCY_NAME=Your Agency
```

---

## 📁 File Locations

| File | Purpose |
|------|---------|
| `app.py` | Main application |
| `.env` | Your credentials |
| `credentials.json` | Google OAuth |
| `token.json` | Google auth token |
| `logs/` | Error logs |
| `services/` | API integrations |
| `templates/` | HTML forms |

---

## 🎯 Role Configuration

Edit `app.py` → `ROLE_CONFIGS`:

```python
ROLE_CONFIGS = {
    'your_role': {
        'folder_templates': ['Folder 1', 'Folder 2'],
        'default_tasks': ['Task 1', 'Task 2']
    }
}
```

---

## 🔧 Common Fixes

### Google Drive Auth Failed
```bash
rm token.json
python app.py
```

### ClickUp Not Working
- Check API token has write permissions
- Verify Team ID and Space ID
- Review logs for specific error

### Emails Not Sending
- Use Gmail App Password
- Check SMTP settings
- Test: `telnet smtp.gmail.com 587`

### AI Generation Failing
- Check OpenAI credits
- Verify API key
- Review rate limits

---

## 📊 What Gets Created

### Google Drive
```
Employee_Name_2025/
├── 01 - Training & Onboarding/
├── 02 - Department Resources/
├── 03 - Client Projects/
├── 04 - Personal Development/
└── 05 - HR & Admin/
```

### ClickUp
- Onboarding folder
- Task list with 15+ tasks
- Dated for 90 days

### Airtable
- Employee record
- Links to all resources
- Status tracking

### AI Documents
- Welcome letter
- 90-day roadmap
- Role SOPs
- Culture guide

---

## 🎨 Customization Quick Links

### Change Branding
`templates/index.html` - Update header
`static/css/style.css` - Update colors
`.env` - Update AGENCY_NAME

### Modify Emails
`services/notifications.py` - Edit HTML templates

### Adjust AI Content
`services/ai_generator.py` - Edit prompts

### Add Roles
`app.py` - Add to ROLE_CONFIGS

---

## 🔍 Troubleshooting Checklist

- [ ] `.env` file exists and has all values
- [ ] `credentials.json` in project root
- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] Google Drive API enabled
- [ ] ClickUp API token valid
- [ ] Airtable base and table exist
- [ ] OpenAI has credits
- [ ] SMTP credentials correct

---

## 📈 Success Metrics

| Metric | Target |
|--------|--------|
| Setup time | < 30 min |
| Onboarding time | < 15 min |
| Manual steps | 1 (form) |
| Automation rate | > 95% |
| Time saved | 15-25 hrs |

---

## 🆘 Support Resources

**Documentation:**
- README.md - Overview
- SETUP_GUIDE.md - Step-by-step setup
- PROJECT_OVERVIEW.md - Architecture

**Logs:**
```bash
ls logs/
tail -f logs/onboarding_*.log
```

**API Docs:**
- [Google Drive](https://developers.google.com/drive)
- [ClickUp](https://clickup.com/api)
- [Airtable](https://airtable.com/api)
- [OpenAI](https://platform.openai.com/docs)

---

## 💡 Pro Tips

1. **Run demo first** - Verify all integrations work
2. **Check logs often** - Catch issues early
3. **Test emails** - Use your own email first
4. **Customize gradually** - Start with defaults
5. **Monitor API usage** - Stay within limits
6. **Backup .env** - Store securely (not in git)
7. **Update credentials** - Rotate keys regularly

---

## 🎯 Common Tasks

### Add New Employee
1. Send them: http://yourdomain.com/onboard
2. They fill form (5 min)
3. System creates workspace (15 min)
4. Done!

### View Recent Onboardings
Check Airtable "Employees" table

### Retry Failed Onboarding
Check logs for error, fix issue, re-submit form

### Update Templates
Edit files in Drive folder structure manually

---

## 📞 Emergency Contacts

If something breaks:

1. Check logs: `tail -f logs/*.log`
2. Review error message
3. Check API status pages
4. Verify credentials still valid
5. Test each integration separately

---

**Keep this card handy for quick reference!**
