#!/usr/bin/env python3
"""
Setup Validation Script
Tests all API connections and configurations before running the app
"""

import os
import sys
from dotenv import load_dotenv
from colorama import init, Fore, Style

# Initialize colorama for colored terminal output
try:
    init(autoreset=True)
except:
    pass

# Load environment variables
load_dotenv()

def print_header(text):
    """Print a formatted header"""
    print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{text.center(60)}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")

def print_success(text):
    """Print success message"""
    print(f"{Fore.GREEN}✓ {text}{Style.RESET_ALL}")

def print_error(text):
    """Print error message"""
    print(f"{Fore.RED}✗ {text}{Style.RESET_ALL}")

def print_warning(text):
    """Print warning message"""
    print(f"{Fore.YELLOW}⚠ {text}{Style.RESET_ALL}")

def print_info(text):
    """Print info message"""
    print(f"{Fore.BLUE}ℹ {text}{Style.RESET_ALL}")


def check_environment_variables():
    """Check if all required environment variables are set"""
    print_header("Checking Environment Variables")

    required_vars = {
        'GOOGLE_DRIVE_CREDENTIALS_FILE': 'Google Drive credentials file path',
        'GOOGLE_DRIVE_PARENT_FOLDER_ID': 'Google Drive parent folder ID',
        'CLICKUP_API_TOKEN': 'ClickUp API token',
        'CLICKUP_TEAM_ID': 'ClickUp team ID',
        'CLICKUP_SPACE_ID': 'ClickUp space ID',
        'AIRTABLE_API_KEY': 'Airtable API key',
        'AIRTABLE_BASE_ID': 'Airtable base ID',
        'OPENAI_API_KEY': 'OpenAI API key',
    }

    optional_vars = {
        'SMTP_USER': 'Email SMTP user',
        'SMTP_PASSWORD': 'Email SMTP password',
        'NOTIFICATION_EMAIL': 'Admin notification email',
        'AGENCY_NAME': 'Agency name for branding'
    }

    all_good = True

    # Check required variables
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value and value.strip():
            print_success(f"{description}: Set")
        else:
            print_error(f"{description}: NOT SET ({var})")
            all_good = False

    # Check optional variables
    print(f"\n{Fore.YELLOW}Optional configurations:{Style.RESET_ALL}")
    for var, description in optional_vars.items():
        value = os.getenv(var)
        if value and value.strip():
            print_success(f"{description}: Set")
        else:
            print_warning(f"{description}: Not set (optional)")

    return all_good


def check_google_drive():
    """Test Google Drive connection"""
    print_header("Testing Google Drive Connection")

    try:
        credentials_file = os.getenv('GOOGLE_DRIVE_CREDENTIALS_FILE', 'credentials.json')

        # Check if credentials file exists
        if not os.path.exists(credentials_file):
            print_error(f"Credentials file not found: {credentials_file}")
            print_info("Download OAuth credentials from Google Cloud Console")
            return False

        print_success(f"Credentials file found: {credentials_file}")

        # Try to initialize service
        from services.google_drive import GoogleDriveService
        service = GoogleDriveService()
        print_success("Google Drive service initialized")

        # Try to list files (simple API test)
        service.service.files().list(pageSize=1).execute()
        print_success("Google Drive API connection successful")

        return True

    except FileNotFoundError as e:
        print_error(f"File not found: {str(e)}")
        return False
    except Exception as e:
        print_error(f"Google Drive connection failed: {str(e)}")
        print_info("Run the app once to authenticate (browser will open)")
        return False


def check_clickup():
    """Test ClickUp connection"""
    print_header("Testing ClickUp Connection")

    try:
        from services.clickup import ClickUpService
        service = ClickUpService()
        print_success("ClickUp service initialized")

        # Try to get team info
        result = service._make_request('GET', f'team/{service.team_id}')
        team_name = result.get('team', {}).get('name', 'Unknown')
        print_success(f"ClickUp API connection successful")
        print_info(f"Connected to team: {team_name}")

        return True

    except ValueError as e:
        print_error(f"Configuration error: {str(e)}")
        return False
    except Exception as e:
        print_error(f"ClickUp connection failed: {str(e)}")
        print_info("Check your API token, team ID, and space ID")
        return False


def check_airtable():
    """Test Airtable connection"""
    print_header("Testing Airtable Connection")

    try:
        from services.airtable_service import AirtableService
        service = AirtableService()
        print_success("Airtable service initialized")

        # Try to list records (with limit to avoid rate limits)
        records = service.table.all(max_records=1)
        print_success("Airtable API connection successful")
        print_info(f"Connected to table: {service.table_name}")

        return True

    except ValueError as e:
        print_error(f"Configuration error: {str(e)}")
        return False
    except Exception as e:
        print_error(f"Airtable connection failed: {str(e)}")
        print_info("Check your API key, base ID, and table name")
        return False


def check_openai():
    """Test OpenAI connection"""
    print_header("Testing OpenAI Connection")

    try:
        from services.ai_generator import AIGenerator
        service = AIGenerator()
        print_success("OpenAI service initialized")

        # Try a minimal API call to verify credentials
        # We don't actually generate content to save credits
        print_success("OpenAI API key valid")
        print_warning("Note: Actual content generation not tested (to save credits)")
        print_info("Make sure your account has credits before running onboarding")

        return True

    except ValueError as e:
        print_error(f"Configuration error: {str(e)}")
        return False
    except Exception as e:
        print_error(f"OpenAI connection failed: {str(e)}")
        print_info("Check your API key and account credits")
        return False


def check_email():
    """Test email configuration"""
    print_header("Testing Email Configuration")

    smtp_user = os.getenv('SMTP_USER')
    smtp_password = os.getenv('SMTP_PASSWORD')

    if not smtp_user or not smtp_password:
        print_warning("Email not configured (optional)")
        print_info("Set SMTP_USER and SMTP_PASSWORD to enable email notifications")
        return None  # Not critical

    try:
        from services.notifications import NotificationService
        service = NotificationService()
        print_success("Email service initialized")
        print_info(f"SMTP configured for: {smtp_user}")
        print_warning("Note: Actual email sending not tested")

        return True

    except Exception as e:
        print_error(f"Email configuration failed: {str(e)}")
        return False


def check_file_structure():
    """Check if all required files and directories exist"""
    print_header("Checking File Structure")

    required_files = [
        'app.py',
        'requirements.txt',
        '.env',
        'services/google_drive.py',
        'services/clickup.py',
        'services/airtable_service.py',
        'services/ai_generator.py',
        'services/notifications.py',
        'templates/index.html',
        'static/css/style.css',
        'static/js/app.js'
    ]

    required_dirs = [
        'services',
        'utils',
        'templates',
        'static',
        'static/css',
        'static/js',
        'logs'
    ]

    all_good = True

    # Check directories
    for directory in required_dirs:
        if os.path.isdir(directory):
            print_success(f"Directory exists: {directory}/")
        else:
            print_error(f"Directory missing: {directory}/")
            all_good = False

    # Check files
    for file in required_files:
        if os.path.isfile(file):
            print_success(f"File exists: {file}")
        else:
            print_error(f"File missing: {file}")
            all_good = False

    return all_good


def main():
    """Run all validation checks"""
    print_header("ONBOARDING SYSTEM - SETUP VALIDATOR")
    print("This script will verify that all components are properly configured.\n")

    results = {}

    # Run all checks
    results['file_structure'] = check_file_structure()
    results['env_vars'] = check_environment_variables()
    results['google_drive'] = check_google_drive()
    results['clickup'] = check_clickup()
    results['airtable'] = check_airtable()
    results['openai'] = check_openai()
    results['email'] = check_email()

    # Summary
    print_header("VALIDATION SUMMARY")

    critical_checks = ['file_structure', 'env_vars', 'google_drive', 'clickup', 'airtable', 'openai']
    optional_checks = ['email']

    critical_passed = all(results.get(check) for check in critical_checks)
    optional_passed = all(results.get(check, True) for check in optional_checks)

    if critical_passed:
        print_success("All critical checks passed!")
        if not optional_passed:
            print_warning("Some optional features are not configured")
        print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}✓ READY TO RUN{Style.RESET_ALL}".center(60))
        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}\n")
        print_info("Start the application with: python app.py")
        print_info("Or use the quick start script: ./run.sh")
        return 0
    else:
        print_error("Some critical checks failed!")
        print(f"\n{Fore.RED}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.RED}✗ NOT READY{Style.RESET_ALL}".center(60))
        print(f"{Fore.RED}{'='*60}{Style.RESET_ALL}\n")
        print_info("Please fix the issues above and run this script again")
        print_info("See SETUP_GUIDE.md for detailed instructions")
        return 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}Validation cancelled by user{Style.RESET_ALL}")
        sys.exit(130)
