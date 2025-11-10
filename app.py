import os
import logging
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import threading

from services.google_drive import GoogleDriveService
from services.clickup import ClickUpService
from services.airtable_service import AirtableService
from services.ai_generator import AIGenerator
from services.notifications import NotificationService
from utils.validators import validate_onboarding_data
from utils.logger import setup_logger

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')

# Setup logging
logger = setup_logger()

# Role-based configurations
ROLE_CONFIGS = {
    'copywriter': {
        'folder_templates': ['Client Briefs', 'Copy Samples', 'Brand Guidelines'],
        'default_tasks': ['Complete writing style guide training', 'Review top 5 client projects', 'First copy assignment']
    },
    'designer': {
        'folder_templates': ['Design Assets', 'Brand Kits', 'Inspiration Board'],
        'default_tasks': ['Software setup (Adobe CC)', 'Review design system', 'First design assignment']
    },
    'strategist': {
        'folder_templates': ['Strategy Frameworks', 'Market Research', 'Client Audits'],
        'default_tasks': ['Review strategy templates', 'Shadow strategy call', 'First strategy deck']
    },
    'project_manager': {
        'folder_templates': ['Project Templates', 'Client Contracts', 'Timeline Tools'],
        'default_tasks': ['ClickUp training', 'Meet all department leads', 'Shadow PM on active project']
    },
    'account_manager': {
        'folder_templates': ['Client Communications', 'Proposals', 'Reporting Templates'],
        'default_tasks': ['CRM training', 'Review client onboarding process', 'First client call']
    }
}


@app.route('/')
def index():
    """Render the employee onboarding intake form"""
    return render_template('index.html',
                         agency_name=os.getenv('AGENCY_NAME'),
                         roles=list(ROLE_CONFIGS.keys()))


@app.route('/onboard', methods=['POST'])
def onboard_employee():
    """Handle employee onboarding submission"""
    try:
        # Get form data
        data = request.get_json() if request.is_json else request.form.to_dict()

        # Validate data
        is_valid, errors = validate_onboarding_data(data)
        if not is_valid:
            return jsonify({'success': False, 'errors': errors}), 400

        # Generate unique onboarding ID
        onboarding_id = f"ONB-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        data['onboarding_id'] = onboarding_id

        logger.info(f"Starting onboarding for {data.get('full_name')} - ID: {onboarding_id}")

        # Process onboarding in background thread
        thread = threading.Thread(target=process_onboarding, args=(data,))
        thread.start()

        return jsonify({
            'success': True,
            'message': 'Onboarding initiated! The employee will receive an email within 15 minutes.',
            'onboarding_id': onboarding_id
        }), 202

    except Exception as e:
        logger.error(f"Error in onboard_employee: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'error': 'An unexpected error occurred'}), 500


@app.route('/demo', methods=['POST'])
def demo_onboarding():
    """Run a demo onboarding with sample data"""
    demo_data = {
        'full_name': 'Jane Smith',
        'email': 'jane.smith@demo.com',
        'role': 'copywriter',
        'department': 'Content',
        'start_date': datetime.now().strftime('%Y-%m-%d'),
        'manager_name': 'Sarah Johnson',
        'manager_email': 'sarah@demo.com',
        'is_demo': True
    }

    try:
        onboarding_id = f"DEMO-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        demo_data['onboarding_id'] = onboarding_id

        logger.info(f"Starting DEMO onboarding - ID: {onboarding_id}")

        # Process demo in background
        thread = threading.Thread(target=process_onboarding, args=(demo_data,))
        thread.start()

        return jsonify({
            'success': True,
            'message': 'Demo onboarding initiated!',
            'onboarding_id': onboarding_id
        }), 202

    except Exception as e:
        logger.error(f"Error in demo_onboarding: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500


def process_onboarding(data):
    """
    Process employee onboarding workflow
    This runs in a background thread
    """
    onboarding_id = data.get('onboarding_id')

    try:
        # Initialize services
        drive_service = GoogleDriveService()
        clickup_service = ClickUpService()
        airtable_service = AirtableService()
        ai_generator = AIGenerator()
        notification_service = NotificationService()

        results = {
            'onboarding_id': onboarding_id,
            'employee_name': data.get('full_name'),
            'status': 'in_progress',
            'steps': {}
        }

        # Step 1: Create Google Drive folder structure
        logger.info(f"[{onboarding_id}] Creating Google Drive folders...")
        try:
            role_config = ROLE_CONFIGS.get(data.get('role', '').lower(), {})
            drive_result = drive_service.create_employee_folders(
                employee_name=data.get('full_name'),
                role=data.get('role'),
                custom_folders=role_config.get('folder_templates', [])
            )
            results['steps']['google_drive'] = {
                'status': 'success',
                'folder_id': drive_result.get('root_folder_id'),
                'folder_url': drive_result.get('folder_url')
            }
            logger.info(f"[{onboarding_id}] Google Drive folders created successfully")
        except Exception as e:
            logger.error(f"[{onboarding_id}] Google Drive error: {str(e)}", exc_info=True)
            results['steps']['google_drive'] = {'status': 'failed', 'error': str(e)}

        # Step 2: Generate AI documents
        logger.info(f"[{onboarding_id}] Generating AI documents...")
        try:
            ai_docs = ai_generator.generate_onboarding_docs(
                employee_name=data.get('full_name'),
                role=data.get('role'),
                department=data.get('department'),
                manager_name=data.get('manager_name')
            )

            # Upload AI docs to Drive
            if results['steps']['google_drive']['status'] == 'success':
                drive_service.upload_documents(
                    folder_id=results['steps']['google_drive']['folder_id'],
                    documents=ai_docs
                )

            results['steps']['ai_documents'] = {
                'status': 'success',
                'documents_created': len(ai_docs)
            }
            logger.info(f"[{onboarding_id}] AI documents generated successfully")
        except Exception as e:
            logger.error(f"[{onboarding_id}] AI generation error: {str(e)}", exc_info=True)
            results['steps']['ai_documents'] = {'status': 'failed', 'error': str(e)}

        # Step 3: Create ClickUp tasks
        logger.info(f"[{onboarding_id}] Creating ClickUp tasks...")
        try:
            role_config = ROLE_CONFIGS.get(data.get('role', '').lower(), {})
            clickup_result = clickup_service.create_onboarding_tasks(
                employee_name=data.get('full_name'),
                role=data.get('role'),
                start_date=data.get('start_date'),
                manager_name=data.get('manager_name'),
                custom_tasks=role_config.get('default_tasks', [])
            )
            results['steps']['clickup'] = {
                'status': 'success',
                'list_id': clickup_result.get('list_id'),
                'tasks_created': clickup_result.get('tasks_created')
            }
            logger.info(f"[{onboarding_id}] ClickUp tasks created successfully")
        except Exception as e:
            logger.error(f"[{onboarding_id}] ClickUp error: {str(e)}", exc_info=True)
            results['steps']['clickup'] = {'status': 'failed', 'error': str(e)}

        # Step 4: Create Airtable record
        logger.info(f"[{onboarding_id}] Creating Airtable record...")
        try:
            airtable_data = {
                'Full Name': data.get('full_name'),
                'Email': data.get('email'),
                'Role': data.get('role'),
                'Department': data.get('department'),
                'Start Date': data.get('start_date'),
                'Manager': data.get('manager_name'),
                'Onboarding ID': onboarding_id,
                'Status': 'Onboarding Complete',
                'Drive Folder': results['steps']['google_drive'].get('folder_url', ''),
                'ClickUp List': results['steps']['clickup'].get('list_id', '')
            }
            airtable_result = airtable_service.create_employee_record(airtable_data)
            results['steps']['airtable'] = {
                'status': 'success',
                'record_id': airtable_result.get('record_id')
            }
            logger.info(f"[{onboarding_id}] Airtable record created successfully")
        except Exception as e:
            logger.error(f"[{onboarding_id}] Airtable error: {str(e)}", exc_info=True)
            results['steps']['airtable'] = {'status': 'failed', 'error': str(e)}

        # Step 5: Send notifications
        logger.info(f"[{onboarding_id}] Sending notifications...")
        try:
            # Send to employee
            notification_service.send_employee_welcome_email(
                employee_email=data.get('email'),
                employee_name=data.get('full_name'),
                drive_url=results['steps']['google_drive'].get('folder_url', ''),
                start_date=data.get('start_date')
            )

            # Send to manager (if not demo)
            if not data.get('is_demo'):
                notification_service.send_manager_notification(
                    manager_email=data.get('manager_email'),
                    employee_name=data.get('full_name'),
                    results=results
                )

            results['steps']['notifications'] = {'status': 'success'}
            logger.info(f"[{onboarding_id}] Notifications sent successfully")
        except Exception as e:
            logger.error(f"[{onboarding_id}] Notification error: {str(e)}", exc_info=True)
            results['steps']['notifications'] = {'status': 'failed', 'error': str(e)}

        # Final status
        results['status'] = 'completed'
        logger.info(f"[{onboarding_id}] Onboarding completed successfully!")

    except Exception as e:
        logger.error(f"[{onboarding_id}] Fatal error in process_onboarding: {str(e)}", exc_info=True)
        results['status'] = 'failed'
        results['error'] = str(e)


@app.route('/health')
def health():
    """Basic health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


@app.route('/health/detailed')
def health_detailed():
    """Detailed health check that tests all integrations"""
    health_status = {
        'timestamp': datetime.now().isoformat(),
        'overall_status': 'healthy',
        'services': {}
    }

    # Test Google Drive
    try:
        drive_service = GoogleDriveService()
        drive_service.service.files().list(pageSize=1).execute()
        health_status['services']['google_drive'] = {
            'status': 'healthy',
            'message': 'Connected successfully'
        }
    except Exception as e:
        health_status['services']['google_drive'] = {
            'status': 'unhealthy',
            'message': str(e)
        }
        health_status['overall_status'] = 'degraded'

    # Test ClickUp
    try:
        clickup_service = ClickUpService()
        clickup_service._make_request('GET', f'team/{clickup_service.team_id}')
        health_status['services']['clickup'] = {
            'status': 'healthy',
            'message': 'Connected successfully'
        }
    except Exception as e:
        health_status['services']['clickup'] = {
            'status': 'unhealthy',
            'message': str(e)
        }
        health_status['overall_status'] = 'degraded'

    # Test Airtable
    try:
        airtable_service = AirtableService()
        airtable_service.table.all(max_records=1)
        health_status['services']['airtable'] = {
            'status': 'healthy',
            'message': 'Connected successfully'
        }
    except Exception as e:
        health_status['services']['airtable'] = {
            'status': 'unhealthy',
            'message': str(e)
        }
        health_status['overall_status'] = 'degraded'

    # Test OpenAI
    try:
        ai_generator = AIGenerator()
        health_status['services']['openai'] = {
            'status': 'healthy',
            'message': 'API key configured'
        }
    except Exception as e:
        health_status['services']['openai'] = {
            'status': 'unhealthy',
            'message': str(e)
        }
        health_status['overall_status'] = 'degraded'

    # Test Email (optional)
    try:
        notification_service = NotificationService()
        if notification_service.smtp_user and notification_service.smtp_password:
            health_status['services']['email'] = {
                'status': 'healthy',
                'message': 'SMTP configured'
            }
        else:
            health_status['services']['email'] = {
                'status': 'not_configured',
                'message': 'SMTP credentials not set (optional)'
            }
    except Exception as e:
        health_status['services']['email'] = {
            'status': 'unhealthy',
            'message': str(e)
        }

    # Determine HTTP status code
    status_code = 200 if health_status['overall_status'] == 'healthy' else 503

    return jsonify(health_status), status_code


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
