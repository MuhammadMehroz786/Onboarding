# Google Drive Setup - Complete! ✅

## ✅ What's Done

Your Google OAuth credentials have been saved and configured!

**File created:** `credentials.json`
**Format:** Converted to "installed" app format for desktop flow

---

## 🎯 Next Steps

### 1. Create Parent Folder in Google Drive

```bash
# Open Google Drive
open https://drive.google.com
```

**Steps:**
1. Create a new folder named "Employee Onboarding"
2. Open the folder
3. Copy the folder ID from the URL

**Example URL:**
```
https://drive.google.com/drive/folders/1ABC123xyz...
                                          ^^^^^^^^^ This is your folder ID
```

### 2. Add Folder ID to .env

```bash
# Edit .env file
nano .env
```

**Update this line:**
```env
GOOGLE_DRIVE_PARENT_FOLDER_ID=1ABC123xyz_YOUR_ACTUAL_FOLDER_ID
```

**Save and exit** (Ctrl+X, then Y, then Enter)

---

## 🧪 Test Google Drive Connection

Once you've added the folder ID:

```bash
cd /Users/apple/Desktop/Onboarding

# Test the connection
python -c "from services.google_drive import GoogleDriveService; s = GoogleDriveService(); print('✅ Google Drive connected!')"
```

**What will happen:**
1. A browser window will open
2. Sign in to your Google account
3. Grant permission to access Drive
4. Browser will show "Authentication complete"
5. Token saved to `token.json`
6. ✅ You're connected!

---

## ⚠️ Important Notes

### Redirect URI Configuration

If authentication fails, you may need to add redirect URIs in Google Cloud Console:

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Select your project: "aerobic-cyclist-466823-h3"
3. Go to "APIs & Services" → "Credentials"
4. Click on your OAuth 2.0 Client ID
5. Under "Authorized redirect URIs", make sure these are added:
   - `http://localhost:8080/`
   - `http://localhost:8090/`
   - `http://localhost`

Click "Save"

### Scopes Required

The system uses this scope:
- `https://www.googleapis.com/auth/drive.file`

This allows creating folders and uploading files, but only for files the app creates (not access to your entire Drive).

---

## 🎉 What Works After Setup

Once configured, the system will:

✅ Create organized folder structures
✅ Generate 5 standard subfolders
✅ Upload AI-generated documents
✅ Set sharing permissions automatically
✅ Return folder URLs for access

**Example folder structure created:**
```
Employee_Name_2025/
├── 01 - Training & Onboarding/
│   ├── Welcome_Letter.txt
│   ├── Your_First_90_Days.txt
│   └── Company_Culture_Guide.txt
├── 02 - Department Resources/
│   ├── [Role]_SOPs.txt
│   └── [Role-specific folders]
├── 03 - Client Projects/
├── 04 - Personal Development/
└── 05 - HR & Admin/
```

---

## 🔒 Security

**What's saved:**
- ✅ `credentials.json` - Your OAuth client credentials
- ✅ `token.json` - Generated on first auth (contains access token)

**What's protected:**
- ✅ Both files are in `.gitignore` (won't be committed)
- ✅ Token auto-refreshes when expired
- ✅ Minimal permissions (drive.file scope only)

---

## ✅ Configuration Status

| Item | Status |
|------|--------|
| OAuth Credentials | ✅ Configured |
| credentials.json | ✅ Created |
| Format | ✅ Installed app |
| Project ID | ✅ aerobic-cyclist-466823-h3 |
| Client ID | ✅ Set |
| Client Secret | ✅ Set |
| Parent Folder ID | ⏳ Needs your folder ID |
| token.json | ⏳ Generated on first run |

---

## 🚀 Quick Complete Setup

```bash
# 1. Create folder in Drive and get ID
open https://drive.google.com

# 2. Add folder ID to .env
nano .env
# Update: GOOGLE_DRIVE_PARENT_FOLDER_ID=YOUR_FOLDER_ID

# 3. Test connection (will open browser for auth)
python -c "from services.google_drive import GoogleDriveService; s = GoogleDriveService(); print('✅ Connected!')"

# 4. Run full validation
python validate_setup.py
```

---

## 🎯 After Google Drive Works

You'll have **1 of 4 APIs configured:**

- ✅ OpenAI - AI document generation
- ✅ Google Drive - Folder & document management
- ⏳ ClickUp - Task management
- ⏳ Airtable - Employee records
- ⏳ Email - Notifications (optional)

**Next:** Configure ClickUp and Airtable to complete the system!

---

## 💡 Pro Tip

Test Google Drive first before adding other APIs. It's the most visual integration - you'll see folders being created in your Drive, which is very satisfying!

---

**Ready?** Create that folder and add the ID to `.env`! 🚀
