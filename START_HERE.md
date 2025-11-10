# 🚀 START HERE

## Welcome to the Employee Onboarding OS Agent!

This is your complete, production-ready employee onboarding automation system.

---

## ⚡ Quick Start (5 Minutes)

### 1. Check if you're ready to run

```bash
python check_config.py
```

✅ **If it says "Basic configuration looks good!"** → Skip to step 3

❌ **If you see errors** → Continue to step 2

---

### 2. First-time setup (30-45 minutes)

**You need:**
- [ ] Google Cloud account
- [ ] ClickUp account
- [ ] Airtable account
- [ ] OpenAI API key
- [ ] Gmail account (for emails)

**Follow the setup guide:**
```bash
cat SETUP_GUIDE.md
# Or open it in your editor
```

**Key steps:**
1. Get Google Drive credentials
2. Get ClickUp API token
3. Create Airtable base
4. Get OpenAI API key
5. Fill in `.env` file

**Validate setup:**
```bash
python validate_setup.py
```

When you see **"✓ READY TO RUN"** → You're done!

---

### 3. Start the application

```bash
./run.sh
```

**You should see:**
```
✅ Basic configuration looks good!

Starting Flask application...
==================================
 * Running on http://0.0.0.0:5000
```

---

### 4. Test it works

**Open browser:**
```
http://localhost:5000
```

You should see the onboarding form!

**Run demo mode:**
```bash
# In another terminal
curl -X POST http://localhost:5000/demo
```

**Check health:**
```bash
curl http://localhost:5000/health/detailed
```

---

### 5. Onboard your first employee!

1. Open `http://localhost:5000`
2. Fill out the form with real data
3. Use your own email
4. Submit
5. Wait 15 minutes
6. Check your email!

---

## 📖 Full Documentation

| Document | Purpose |
|----------|---------|
| **README.md** | Complete overview and features |
| **SETUP_GUIDE.md** | Detailed setup instructions |
| **TESTING_GUIDE.md** | How to test everything |
| **INTEGRATION_MAP.md** | Technical architecture |
| **PROJECT_OVERVIEW.md** | Business case and ROI |
| **QUICK_REFERENCE.md** | Command cheat sheet |

---

## 🔧 Helpful Commands

```bash
# Check configuration
python check_config.py

# Validate all connections
python validate_setup.py

# Quick connection test
python test_connections.py

# Start the app
./run.sh

# Run demo
curl -X POST http://localhost:5000/demo

# Check health
curl http://localhost:5000/health/detailed

# View logs
tail -f logs/onboarding_*.log
```

---

## ❓ Common Questions

### "Where do I get the API credentials?"

See `SETUP_GUIDE.md` sections:
- Google Drive: Section "Google Drive Setup"
- ClickUp: Section "ClickUp Setup"
- Airtable: Section "Airtable Setup"
- OpenAI: Section "OpenAI Setup"

### "How do I know if everything is working?"

Run these in order:
1. `python check_config.py` ← Quick check
2. `python test_connections.py` ← Test APIs
3. `curl -X POST http://localhost:5000/demo` ← Full test

### "The demo isn't creating anything"

Check logs:
```bash
tail -f logs/onboarding_*.log
```

Look for error messages and check TESTING_GUIDE.md for solutions.

### "Emails aren't sending"

Email is optional. To enable:
1. Get Gmail App Password (not regular password)
2. Add to .env:
   ```env
   SMTP_USER=your-email@gmail.com
   SMTP_PASSWORD=your-app-password
   ```

### "How do I customize it?"

**Easy customizations:**
- Update `.env` for branding
- Edit `services/ai_generator.py` for AI prompts
- Edit `services/notifications.py` for email templates
- Edit `app.py` ROLE_CONFIGS for new roles

**See:** PROJECT_OVERVIEW.md → "Customization Points"

---

## 🎯 What This System Does

When an employee fills out the form, it automatically:

1. **Creates Google Drive structure**
   - Organized folders
   - AI-generated welcome docs
   - Role-specific templates

2. **Generates ClickUp tasks**
   - 90-day onboarding checklist
   - Milestones and reviews
   - Role-specific tasks

3. **Records in Airtable**
   - Employee data
   - Links to everything
   - Status tracking

4. **Sends emails**
   - Welcome email to employee
   - Notification to manager

**Time saved:** 15-25 hours per employee
**Processing time:** 10-15 minutes
**Automation rate:** 95%+

---

## 🆘 Getting Help

**If something isn't working:**

1. **Check logs first:**
   ```bash
   tail -f logs/onboarding_*.log
   ```

2. **Run diagnostics:**
   ```bash
   python validate_setup.py
   ```

3. **Check documentation:**
   - SETUP_GUIDE.md for setup issues
   - TESTING_GUIDE.md for testing issues
   - INTEGRATION_MAP.md for technical details

4. **Common fixes:**
   - Delete `token.json` and restart (Google auth)
   - Verify API keys in `.env`
   - Check API status pages
   - Review error messages in logs

---

## ✅ Success Checklist

Before onboarding real employees, verify:

- [ ] `python check_config.py` passes
- [ ] `python test_connections.py` shows all green
- [ ] Demo mode creates everything correctly
- [ ] You can access the form at localhost:5000
- [ ] Health check shows all services healthy
- [ ] You've tested with your own email
- [ ] Logs show no errors
- [ ] All integrations tested individually

---

## 🎉 You're Ready!

Once everything works:

1. ✅ Customize branding and templates
2. ✅ Train your HR team
3. ✅ Onboard 2-3 test employees
4. ✅ Deploy to production
5. ✅ Scale with confidence!

---

## 🚀 Next Steps

**Today:**
- [ ] Complete setup
- [ ] Run demo mode
- [ ] Test with real data

**This week:**
- [ ] Customize branding
- [ ] Onboard first real employee
- [ ] Get team feedback

**This month:**
- [ ] Deploy to production
- [ ] Create monitoring dashboards
- [ ] Optimize and improve

---

**Questions? Issues? Check the documentation files!**

**Ready to transform your onboarding process? Let's go! 🎯**
