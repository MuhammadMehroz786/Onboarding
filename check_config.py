#!/usr/bin/env python3
"""
Quick Configuration Check
Verifies basic requirements before starting the app
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

def check():
    """Quick check of critical configuration"""
    errors = []
    warnings = []

    # Check .env file
    if not os.path.exists('.env'):
        errors.append(".env file not found")
        return errors, warnings

    # Check critical environment variables
    critical_vars = [
        'GOOGLE_DRIVE_CREDENTIALS_FILE',
        'CLICKUP_API_TOKEN',
        'AIRTABLE_API_KEY',
        'AIRTABLE_BASE_ID',
        'OPENAI_API_KEY'
    ]

    for var in critical_vars:
        if not os.getenv(var):
            errors.append(f"{var} not set in .env")

    # Check credentials file
    creds_file = os.getenv('GOOGLE_DRIVE_CREDENTIALS_FILE', 'credentials.json')
    if not os.path.exists(creds_file):
        errors.append(f"Google credentials file not found: {creds_file}")

    # Check optional but recommended
    if not os.getenv('SMTP_USER'):
        warnings.append("Email not configured (notifications will be skipped)")

    if not os.getenv('AGENCY_NAME'):
        warnings.append("AGENCY_NAME not set (will use default)")

    return errors, warnings


if __name__ == '__main__':
    errors, warnings = check()

    if errors:
        print("❌ Configuration errors found:")
        for error in errors:
            print(f"   - {error}")
        print("\n💡 Run 'python validate_setup.py' for detailed checks")
        print("💡 See SETUP_GUIDE.md for setup instructions")
        sys.exit(1)

    if warnings:
        print("⚠️  Configuration warnings:")
        for warning in warnings:
            print(f"   - {warning}")
        print()

    print("✅ Basic configuration looks good!")
    sys.exit(0)
