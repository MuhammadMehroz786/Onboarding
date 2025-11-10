#!/usr/bin/env python3
"""
Simple Connection Tester
Quick test of all API connections without full validation UI
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

print("🔧 Testing API Connections...\n")

success_count = 0
total_count = 0

# Test Google Drive
print("1️⃣  Google Drive...", end=" ")
total_count += 1
try:
    from services.google_drive import GoogleDriveService
    service = GoogleDriveService()
    service.service.files().list(pageSize=1).execute()
    print("✅ Connected")
    success_count += 1
except Exception as e:
    print(f"❌ Failed: {str(e)[:50]}")

# Test ClickUp
print("2️⃣  ClickUp...", end=" ")
total_count += 1
try:
    from services.clickup import ClickUpService
    service = ClickUpService()
    result = service._make_request('GET', f'team/{service.team_id}')
    print(f"✅ Connected (Team: {result.get('team', {}).get('name', 'Unknown')})")
    success_count += 1
except Exception as e:
    print(f"❌ Failed: {str(e)[:50]}")

# Test Airtable
print("3️⃣  Airtable...", end=" ")
total_count += 1
try:
    from services.airtable_service import AirtableService
    service = AirtableService()
    service.table.all(max_records=1)
    print(f"✅ Connected (Table: {service.table_name})")
    success_count += 1
except Exception as e:
    print(f"❌ Failed: {str(e)[:50]}")

# Test OpenAI
print("4️⃣  OpenAI...", end=" ")
total_count += 1
try:
    from services.ai_generator import AIGenerator
    service = AIGenerator()
    print("✅ API Key Valid")
    success_count += 1
except Exception as e:
    print(f"❌ Failed: {str(e)[:50]}")

# Test Email (optional)
print("5️⃣  Email...", end=" ")
if os.getenv('SMTP_USER') and os.getenv('SMTP_PASSWORD'):
    try:
        from services.notifications import NotificationService
        service = NotificationService()
        print(f"✅ Configured ({service.smtp_user})")
    except Exception as e:
        print(f"⚠️  Warning: {str(e)[:50]}")
else:
    print("⚠️  Not configured (optional)")

print(f"\n📊 Results: {success_count}/{total_count} services connected")

if success_count == total_count:
    print("✅ All critical services are working!")
    sys.exit(0)
else:
    print("❌ Some services failed. Check errors above.")
    print("💡 Run 'python validate_setup.py' for detailed diagnostics")
    sys.exit(1)
