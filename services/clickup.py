import os
import logging
import requests
from datetime import datetime, timedelta
from dateutil import parser

logger = logging.getLogger('onboarding_system')


class ClickUpService:
    """Service for interacting with ClickUp API"""

    def __init__(self):
        self.api_token = os.getenv('CLICKUP_API_TOKEN')
        self.team_id = os.getenv('CLICKUP_TEAM_ID')
        self.space_id = os.getenv('CLICKUP_SPACE_ID')
        self.base_url = 'https://api.clickup.com/api/v2'

        if not self.api_token:
            raise ValueError("CLICKUP_API_TOKEN not found in environment variables")

        self.headers = {
            'Authorization': self.api_token,
            'Content-Type': 'application/json'
        }

    def _make_request(self, method, endpoint, data=None, retries=3):
        """Make HTTP request to ClickUp API with retries"""
        url = f"{self.base_url}/{endpoint}"

        for attempt in range(retries):
            try:
                if method == 'GET':
                    response = requests.get(url, headers=self.headers)
                elif method == 'POST':
                    response = requests.post(url, headers=self.headers, json=data)
                elif method == 'PUT':
                    response = requests.put(url, headers=self.headers, json=data)
                else:
                    raise ValueError(f"Unsupported method: {method}")

                response.raise_for_status()
                return response.json()

            except requests.exceptions.RequestException as e:
                logger.warning(f"ClickUp API request failed (attempt {attempt + 1}/{retries}): {e}")
                if attempt == retries - 1:
                    raise
                continue

    def create_folder(self, folder_name):
        """Create a folder in ClickUp space"""
        try:
            data = {'name': folder_name}
            result = self._make_request('POST', f'space/{self.space_id}/folder', data)
            logger.info(f"Created ClickUp folder: {folder_name} (ID: {result.get('id')})")
            return result

        except Exception as e:
            logger.error(f"Error creating ClickUp folder: {e}")
            raise

    def create_list(self, folder_id, list_name):
        """Create a list in ClickUp folder"""
        try:
            data = {'name': list_name}
            result = self._make_request('POST', f'folder/{folder_id}/list', data)
            logger.info(f"Created ClickUp list: {list_name} (ID: {result.get('id')})")
            return result

        except Exception as e:
            logger.error(f"Error creating ClickUp list: {e}")
            raise

    def create_task(self, list_id, task_data):
        """Create a task in ClickUp list"""
        try:
            result = self._make_request('POST', f'list/{list_id}/task', task_data)
            logger.info(f"Created task: {task_data.get('name')}")
            return result

        except Exception as e:
            logger.error(f"Error creating task: {e}")
            raise

    def create_onboarding_tasks(self, employee_name, role, start_date, manager_name, custom_tasks=None):
        """
        Create complete onboarding task structure for new employee
        """
        try:
            # Create folder for the employee
            folder_name = f"{employee_name} - Onboarding"
            folder = self.create_folder(folder_name)
            folder_id = folder.get('id')

            # Create onboarding list
            list_name = f"Onboarding Checklist"
            task_list = self.create_list(folder_id, list_name)
            list_id = task_list.get('id')

            # Parse start date
            start = parser.parse(start_date) if isinstance(start_date, str) else start_date

            # Define task templates by week
            task_templates = self._get_onboarding_task_templates(role, custom_tasks)

            tasks_created = 0

            for week, tasks in task_templates.items():
                for task in tasks:
                    # Calculate due date based on week
                    due_date = start + timedelta(days=week * 7 + task.get('days_offset', 0))

                    task_data = {
                        'name': task['name'],
                        'description': task.get('description', ''),
                        'priority': task.get('priority', 3),  # 1=urgent, 2=high, 3=normal, 4=low
                        'due_date': int(due_date.timestamp() * 1000),  # ClickUp uses milliseconds
                        'status': 'to do'
                    }

                    # Add assignee if specified
                    if task.get('assignee') == 'employee':
                        # In production, you'd look up the employee's ClickUp user ID
                        pass
                    elif task.get('assignee') == 'manager':
                        # In production, you'd look up the manager's ClickUp user ID
                        pass

                    self.create_task(list_id, task_data)
                    tasks_created += 1

            logger.info(f"Created {tasks_created} onboarding tasks for {employee_name}")

            return {
                'folder_id': folder_id,
                'list_id': list_id,
                'tasks_created': tasks_created
            }

        except Exception as e:
            logger.error(f"Error creating onboarding tasks: {e}", exc_info=True)
            raise

    def _get_onboarding_task_templates(self, role, custom_tasks=None):
        """Get role-specific onboarding task templates organized by week"""

        # Base tasks for all employees
        base_tasks = {
            0: [  # Week 1
                {
                    'name': 'Complete HR paperwork',
                    'description': 'Fill out all required HR forms and submit to HR department',
                    'priority': 2,
                    'days_offset': 0,
                    'assignee': 'employee'
                },
                {
                    'name': 'Set up workstation and equipment',
                    'description': 'Laptop, monitor, software installations',
                    'priority': 2,
                    'days_offset': 0,
                    'assignee': 'employee'
                },
                {
                    'name': 'Meet with manager for orientation',
                    'description': 'Review role expectations, team structure, and first 90 days',
                    'priority': 1,
                    'days_offset': 1,
                    'assignee': 'manager'
                },
                {
                    'name': 'Complete company culture training',
                    'description': 'Watch videos and read materials in your Drive folder',
                    'priority': 3,
                    'days_offset': 2,
                    'assignee': 'employee'
                },
                {
                    'name': 'Set up communication tools (Slack, email, etc.)',
                    'description': 'Join relevant channels and introduce yourself',
                    'priority': 2,
                    'days_offset': 0,
                    'assignee': 'employee'
                }
            ],
            1: [  # Week 2
                {
                    'name': 'Review department processes and SOPs',
                    'description': 'Go through all standard operating procedures in your Drive folder',
                    'priority': 2,
                    'days_offset': 0,
                    'assignee': 'employee'
                },
                {
                    'name': 'Shadow team members',
                    'description': 'Observe how senior team members approach their work',
                    'priority': 2,
                    'days_offset': 1,
                    'assignee': 'employee'
                },
                {
                    'name': 'First small assignment',
                    'description': 'Complete your first project task (assigned by manager)',
                    'priority': 2,
                    'days_offset': 3,
                    'assignee': 'employee'
                }
            ],
            2: [  # Week 3
                {
                    'name': 'Take on independent work',
                    'description': 'Start working on projects with minimal supervision',
                    'priority': 2,
                    'days_offset': 0,
                    'assignee': 'employee'
                },
                {
                    'name': 'Mid-onboarding check-in with manager',
                    'description': 'Discuss progress, challenges, and questions',
                    'priority': 2,
                    'days_offset': 2,
                    'assignee': 'manager'
                }
            ],
            4: [  # Week 5 (30 days)
                {
                    'name': '30-day review',
                    'description': 'Formal review of first month performance and goals',
                    'priority': 1,
                    'days_offset': 0,
                    'assignee': 'manager'
                }
            ],
            8: [  # Week 9 (60 days)
                {
                    'name': '60-day review',
                    'description': 'Review progress, set goals for next 30 days',
                    'priority': 1,
                    'days_offset': 0,
                    'assignee': 'manager'
                }
            ],
            12: [  # Week 13 (90 days)
                {
                    'name': '90-day review',
                    'description': 'Comprehensive review and transition to regular performance cycle',
                    'priority': 1,
                    'days_offset': 0,
                    'assignee': 'manager'
                }
            ]
        }

        # Add custom role-specific tasks
        if custom_tasks:
            for task_name in custom_tasks:
                base_tasks[1].append({
                    'name': task_name,
                    'description': f'Role-specific task for {role}',
                    'priority': 2,
                    'days_offset': 2,
                    'assignee': 'employee'
                })

        return base_tasks
