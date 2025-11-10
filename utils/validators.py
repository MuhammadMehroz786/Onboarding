import re
from datetime import datetime


def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_date(date_string):
    """Validate date format (YYYY-MM-DD)"""
    try:
        datetime.strptime(date_string, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def validate_onboarding_data(data):
    """
    Validate employee onboarding form data
    Returns: (is_valid, errors)
    """
    errors = []

    # Required fields
    required_fields = ['full_name', 'email', 'role', 'start_date', 'manager_name']
    for field in required_fields:
        if not data.get(field) or not str(data.get(field)).strip():
            errors.append(f'{field.replace("_", " ").title()} is required')

    # Email validation
    if data.get('email') and not validate_email(data.get('email')):
        errors.append('Invalid email format')

    if data.get('manager_email') and not validate_email(data.get('manager_email')):
        errors.append('Invalid manager email format')

    # Date validation
    if data.get('start_date') and not validate_date(data.get('start_date')):
        errors.append('Invalid start date format. Use YYYY-MM-DD')

    # Role validation
    valid_roles = ['copywriter', 'designer', 'strategist', 'project_manager', 'account_manager']
    if data.get('role') and data.get('role').lower() not in valid_roles:
        errors.append(f'Invalid role. Must be one of: {", ".join(valid_roles)}')

    is_valid = len(errors) == 0
    return is_valid, errors
