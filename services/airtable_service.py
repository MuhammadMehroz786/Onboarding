import os
import logging
from pyairtable import Api

logger = logging.getLogger('onboarding_system')


class AirtableService:
    """Service for interacting with Airtable API"""

    def __init__(self):
        self.api_key = os.getenv('AIRTABLE_API_KEY')
        self.base_id = os.getenv('AIRTABLE_BASE_ID')
        self.table_name = os.getenv('AIRTABLE_TABLE_NAME', 'Employees')

        if not self.api_key or not self.base_id:
            raise ValueError("AIRTABLE_API_KEY and AIRTABLE_BASE_ID must be set")

        self.api = Api(self.api_key)
        self.table = self.api.table(self.base_id, self.table_name)

    def create_employee_record(self, employee_data, retries=3):
        """
        Create employee record in Airtable
        Returns record ID
        """
        for attempt in range(retries):
            try:
                record = self.table.create(employee_data)
                logger.info(f"Created Airtable record for {employee_data.get('Full Name')} (ID: {record['id']})")

                return {
                    'record_id': record['id'],
                    'created_time': record.get('createdTime')
                }

            except Exception as e:
                logger.warning(f"Airtable create failed (attempt {attempt + 1}/{retries}): {e}")
                if attempt == retries - 1:
                    logger.error(f"Failed to create Airtable record after {retries} attempts")
                    raise
                continue

    def update_employee_record(self, record_id, updates):
        """Update an existing employee record"""
        try:
            record = self.table.update(record_id, updates)
            logger.info(f"Updated Airtable record {record_id}")
            return record

        except Exception as e:
            logger.error(f"Error updating Airtable record {record_id}: {e}")
            raise

    def get_employee_by_email(self, email):
        """Find employee record by email"""
        try:
            formula = f"{{Email}} = '{email}'"
            records = self.table.all(formula=formula)

            if records:
                return records[0]
            return None

        except Exception as e:
            logger.error(f"Error searching for employee by email: {e}")
            raise

    def list_recent_employees(self, limit=10):
        """Get most recent employee records"""
        try:
            records = self.table.all(
                sort=['-Start Date'],
                max_records=limit
            )
            return records

        except Exception as e:
            logger.error(f"Error listing recent employees: {e}")
            raise
