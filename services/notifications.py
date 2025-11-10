import os
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

logger = logging.getLogger('onboarding_system')


class NotificationService:
    """Service for sending email notifications"""

    def __init__(self):
        self.smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_user = os.getenv('SMTP_USER')
        self.smtp_password = os.getenv('SMTP_PASSWORD')
        self.notification_email = os.getenv('NOTIFICATION_EMAIL')
        self.agency_name = os.getenv('AGENCY_NAME', 'Our Agency')

    def _send_email(self, to_email, subject, html_content, retries=3):
        """Send an email via SMTP"""
        if not self.smtp_user or not self.smtp_password:
            logger.warning("SMTP credentials not configured, skipping email")
            return False

        for attempt in range(retries):
            try:
                msg = MIMEMultipart('alternative')
                msg['From'] = f"{self.agency_name} <{self.smtp_user}>"
                msg['To'] = to_email
                msg['Subject'] = subject

                html_part = MIMEText(html_content, 'html')
                msg.attach(html_part)

                with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                    server.starttls()
                    server.login(self.smtp_user, self.smtp_password)
                    server.send_message(msg)

                logger.info(f"Email sent to {to_email}: {subject}")
                return True

            except Exception as e:
                logger.warning(f"Email send failed (attempt {attempt + 1}/{retries}): {e}")
                if attempt == retries - 1:
                    logger.error(f"Failed to send email after {retries} attempts")
                    return False
                continue

    def send_employee_welcome_email(self, employee_email, employee_name, drive_url, start_date):
        """Send welcome email to new employee"""
        subject = f"Welcome to {self.agency_name}! Your Workspace is Ready"

        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
        }}
        .container {{
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
            border-radius: 8px 8px 0 0;
        }}
        .content {{
            background: #f9f9f9;
            padding: 30px;
            border-radius: 0 0 8px 8px;
        }}
        .button {{
            display: inline-block;
            padding: 12px 30px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            margin: 10px 5px;
        }}
        .checklist {{
            background: white;
            padding: 20px;
            border-left: 4px solid #667eea;
            margin: 20px 0;
        }}
        .checklist li {{
            margin: 10px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Welcome to {self.agency_name}!</h1>
            <p>We're excited to have you on the team, {employee_name}!</p>
        </div>
        <div class="content">
            <h2>Your Workspace is Ready</h2>
            <p>We've set up everything you need to hit the ground running on your start date: <strong>{start_date}</strong></p>

            <div class="checklist">
                <h3>What's Waiting for You:</h3>
                <ul>
                    <li><strong>Google Drive Folder</strong> - All your training materials, SOPs, and resources</li>
                    <li><strong>ClickUp Tasks</strong> - Your personalized onboarding checklist</li>
                    <li><strong>90-Day Roadmap</strong> - Clear path for your first three months</li>
                    <li><strong>Welcome Guide</strong> - Everything you need to know about our culture</li>
                </ul>
            </div>

            <p style="text-align: center;">
                <a href="{drive_url}" class="button">Access Your Workspace</a>
            </p>

            <h3>Next Steps:</h3>
            <ol>
                <li>Review the materials in your Google Drive folder</li>
                <li>Check your ClickUp tasks for Day 1 activities</li>
                <li>Reach out if you have any questions!</li>
            </ol>

            <p>We can't wait to work with you. If you have any questions before your start date, don't hesitate to reach out.</p>

            <p>Welcome aboard!<br>
            <strong>The {self.agency_name} Team</strong></p>
        </div>
    </div>
</body>
</html>
"""

        return self._send_email(employee_email, subject, html_content)

    def send_manager_notification(self, manager_email, employee_name, results):
        """Send notification to manager about new employee onboarding"""
        if not manager_email:
            logger.info("No manager email provided, skipping notification")
            return

        subject = f"Onboarding Complete: {employee_name}"

        # Build status summary
        steps_html = ""
        for step, details in results.get('steps', {}).items():
            status = details.get('status', 'unknown')
            icon = "✓" if status == 'success' else "✗"
            color = "#27ae60" if status == 'success' else "#e74c3c"
            steps_html += f'<li style="color: {color}">{icon} {step.replace("_", " ").title()}</li>'

        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
        }}
        .container {{
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: #667eea;
            color: white;
            padding: 20px;
            border-radius: 8px 8px 0 0;
        }}
        .content {{
            background: #f9f9f9;
            padding: 20px;
            border-radius: 0 0 8px 8px;
        }}
        .status-box {{
            background: white;
            padding: 15px;
            margin: 15px 0;
            border-left: 4px solid #667eea;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>New Employee Onboarding Complete</h2>
        </div>
        <div class="content">
            <p>Hi there,</p>
            <p>The onboarding process has been completed for <strong>{employee_name}</strong>.</p>

            <div class="status-box">
                <h3>Setup Status:</h3>
                <ul>
                    {steps_html}
                </ul>
            </div>

            <p><strong>Onboarding ID:</strong> {results.get('onboarding_id')}</p>

            <p>The employee has been sent a welcome email with access to their workspace and next steps.</p>

            <p><strong>Your Action Items:</strong></p>
            <ul>
                <li>Schedule a Day 1 orientation meeting</li>
                <li>Review their ClickUp tasks and assign yourself where needed</li>
                <li>Ensure they have all necessary access and equipment</li>
            </ul>

            <p>Best,<br>
            {self.agency_name} Onboarding System</p>
        </div>
    </div>
</body>
</html>
"""

        return self._send_email(manager_email, subject, html_content)

    def send_admin_alert(self, error_message, onboarding_id):
        """Send alert to admin about onboarding failure"""
        if not self.notification_email:
            logger.warning("No notification email configured for admin alerts")
            return

        subject = f"Onboarding Error Alert - {onboarding_id}"

        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
        }}
        .container {{
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: #e74c3c;
            color: white;
            padding: 20px;
            border-radius: 8px 8px 0 0;
        }}
        .content {{
            background: #f9f9f9;
            padding: 20px;
            border-radius: 0 0 8px 8px;
        }}
        .error-box {{
            background: #fff;
            border: 2px solid #e74c3c;
            padding: 15px;
            margin: 15px 0;
            border-radius: 4px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>⚠️ Onboarding Error</h2>
        </div>
        <div class="content">
            <p><strong>Onboarding ID:</strong> {onboarding_id}</p>
            <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>

            <div class="error-box">
                <h3>Error Details:</h3>
                <p>{error_message}</p>
            </div>

            <p>Please check the logs for more details and take appropriate action.</p>
        </div>
    </div>
</body>
</html>
"""

        return self._send_email(self.notification_email, subject, html_content)
