import os
import io
import logging
from datetime import datetime
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from googleapiclient.errors import HttpError

logger = logging.getLogger('onboarding_system')

# Scopes required for Google Drive
SCOPES = ['https://www.googleapis.com/auth/drive.file']


class GoogleDriveService:
    """Service for interacting with Google Drive API"""

    def __init__(self):
        self.service = self._get_drive_service()

    def _get_drive_service(self):
        """Authenticate and return Google Drive service"""
        creds = None
        token_file = os.getenv('GOOGLE_DRIVE_TOKEN_FILE', 'token.json')
        credentials_file = os.getenv('GOOGLE_DRIVE_CREDENTIALS_FILE', 'credentials.json')

        # Check if token file exists
        if os.path.exists(token_file):
            creds = Credentials.from_authorized_user_file(token_file, SCOPES)

        # If credentials are invalid or don't exist, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(credentials_file):
                    raise FileNotFoundError(
                        f"Google credentials file not found: {credentials_file}. "
                        "Please download it from Google Cloud Console."
                    )
                flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for future use
            with open(token_file, 'w') as token:
                token.write(creds.to_json())

        return build('drive', 'v3', credentials=creds)

    def create_folder(self, folder_name, parent_folder_id=None):
        """
        Create a folder in Google Drive
        Returns folder ID and URL
        """
        try:
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }

            if parent_folder_id:
                file_metadata['parents'] = [parent_folder_id]
            else:
                # Use default parent folder from env if specified
                default_parent = os.getenv('GOOGLE_DRIVE_PARENT_FOLDER_ID')
                if default_parent:
                    file_metadata['parents'] = [default_parent]

            folder = self.service.files().create(
                body=file_metadata,
                fields='id, webViewLink'
            ).execute()

            logger.info(f"Created folder: {folder_name} (ID: {folder.get('id')})")

            return {
                'folder_id': folder.get('id'),
                'folder_url': folder.get('webViewLink')
            }

        except HttpError as error:
            logger.error(f"Error creating folder {folder_name}: {error}")
            raise

    def create_employee_folders(self, employee_name, role, custom_folders=None):
        """
        Create complete folder structure for new employee
        Returns root folder ID and URL
        """
        try:
            # Sanitize employee name for folder
            safe_name = employee_name.replace('/', '-').replace('\\', '-')
            timestamp = datetime.now().strftime('%Y')
            root_folder_name = f"{safe_name}_{timestamp}"

            # Create root folder
            root_folder = self.create_folder(root_folder_name)
            root_folder_id = root_folder['folder_id']

            # Standard folder structure
            standard_folders = [
                '01 - Training & Onboarding',
                '02 - Department Resources',
                '03 - Client Projects',
                '04 - Personal Development',
                '05 - HR & Admin'
            ]

            # Create standard folders
            for folder_name in standard_folders:
                self.create_folder(folder_name, root_folder_id)

            # Create role-specific subfolders in Department Resources
            if custom_folders:
                dept_resources_folders = self.service.files().list(
                    q=f"name='02 - Department Resources' and '{root_folder_id}' in parents",
                    fields='files(id)'
                ).execute()

                if dept_resources_folders.get('files'):
                    dept_folder_id = dept_resources_folders['files'][0]['id']
                    for custom_folder in custom_folders:
                        self.create_folder(custom_folder, dept_folder_id)

            # Set folder permissions (anyone with link can view)
            self._share_folder(root_folder_id)

            logger.info(f"Employee folder structure created for {employee_name}")

            return {
                'root_folder_id': root_folder_id,
                'folder_url': root_folder['folder_url'],
                'folder_name': root_folder_name
            }

        except Exception as e:
            logger.error(f"Error creating employee folders: {e}", exc_info=True)
            raise

    def _share_folder(self, folder_id):
        """Make folder viewable by anyone with the link"""
        try:
            permission = {
                'type': 'anyone',
                'role': 'writer'  # Change to 'reader' for read-only access
            }
            self.service.permissions().create(
                fileId=folder_id,
                body=permission,
                fields='id'
            ).execute()
            logger.info(f"Folder {folder_id} shared with link access")
        except HttpError as error:
            logger.warning(f"Could not share folder {folder_id}: {error}")

    def upload_document(self, folder_id, file_name, content, mime_type='text/plain'):
        """
        Upload a document to Google Drive
        """
        try:
            file_metadata = {
                'name': file_name,
                'parents': [folder_id]
            }

            # Convert content to bytes if it's a string
            if isinstance(content, str):
                content = content.encode('utf-8')

            media = MediaIoBaseUpload(
                io.BytesIO(content),
                mimetype=mime_type,
                resumable=True
            )

            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, webViewLink'
            ).execute()

            logger.info(f"Uploaded document: {file_name} (ID: {file.get('id')})")

            return {
                'file_id': file.get('id'),
                'file_url': file.get('webViewLink')
            }

        except HttpError as error:
            logger.error(f"Error uploading document {file_name}: {error}")
            raise

    def upload_documents(self, folder_id, documents):
        """
        Upload multiple documents to a folder
        documents: list of dicts with 'name', 'content', 'mime_type', 'subfolder' (optional)
        """
        uploaded = []

        # Get folder structure
        folders = {}
        try:
            results = self.service.files().list(
                q=f"'{folder_id}' in parents and mimeType='application/vnd.google-apps.folder'",
                fields='files(id, name)'
            ).execute()

            for folder in results.get('files', []):
                folders[folder['name']] = folder['id']
        except Exception as e:
            logger.warning(f"Could not get folder structure: {e}")

        for doc in documents:
            try:
                # Determine target folder
                target_folder_id = folder_id
                if doc.get('subfolder') and doc['subfolder'] in folders:
                    target_folder_id = folders[doc['subfolder']]

                result = self.upload_document(
                    folder_id=target_folder_id,
                    file_name=doc['name'],
                    content=doc['content'],
                    mime_type=doc.get('mime_type', 'text/plain')
                )
                uploaded.append(result)

            except Exception as e:
                logger.error(f"Failed to upload {doc.get('name')}: {e}")
                # Continue with other documents

        return uploaded
