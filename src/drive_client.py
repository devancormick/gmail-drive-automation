"""
Google Drive API client for file upload and folder management.
"""

import os
from typing import Optional, List
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError


class DriveClient:
    """Client for interacting with Google Drive API."""
    
    SCOPES = ['https://www.googleapis.com/auth/drive.file']
    
    def __init__(self, credentials_file: str = 'credentials.json',
                 token_file: str = 'token.json'):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Drive API using OAuth2."""
        creds = None
        
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('drive', 'v3', credentials=creds)
    
    def create_folder(self, folder_name: str, parent_folder_id: Optional[str] = None) -> Optional[str]:
        """
        Create a folder in Google Drive.
        
        Args:
            folder_name: Name of the folder to create
            parent_folder_id: ID of parent folder (None for root)
        
        Returns:
            Folder ID if successful, None otherwise
        """
        try:
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            if parent_folder_id:
                file_metadata['parents'] = [parent_folder_id]
            
            folder = self.service.files().create(
                body=file_metadata, fields='id').execute()
            return folder.get('id')
        except HttpError as error:
            print(f'An error occurred while creating folder: {error}')
            return None
    
    def get_or_create_folder(self, folder_path: str) -> Optional[str]:
        """
        Get or create folder structure from path.
        
        Args:
            folder_path: Path like "Jobs/12345" or "Quotes/67890"
        
        Returns:
            Folder ID of the deepest folder
        """
        folder_names = folder_path.split('/')
        current_parent_id = None
        
        for folder_name in folder_names:
            if not folder_name:
                continue
            
            # Search for existing folder
            query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder'"
            if current_parent_id:
                query += f" and '{current_parent_id}' in parents"
            
            try:
                results = self.service.files().list(
                    q=query, spaces='drive', fields='files(id, name)').execute()
                folders = results.get('files', [])
                
                if folders:
                    current_parent_id = folders[0]['id']
                else:
                    current_parent_id = self.create_folder(folder_name, current_parent_id)
                    if not current_parent_id:
                        return None
            except HttpError as error:
                print(f'An error occurred while searching folder: {error}')
                return None
        
        return current_parent_id
    
    def upload_file(self, file_path: str, folder_id: Optional[str] = None,
                   file_name: Optional[str] = None) -> Optional[str]:
        """
        Upload a file to Google Drive.
        
        Args:
            file_path: Local path to the file
            folder_id: ID of folder to upload to (None for root)
            file_name: Custom name for the file (uses local filename if None)
        
        Returns:
            File ID if successful, None otherwise
        """
        try:
            if not file_name:
                file_name = os.path.basename(file_path)
            
            file_metadata = {'name': file_name}
            if folder_id:
                file_metadata['parents'] = [folder_id]
            
            media = MediaFileUpload(file_path, resumable=True)
            file = self.service.files().create(
                body=file_metadata, media_body=media, fields='id').execute()
            
            return file.get('id')
        except HttpError as error:
            print(f'An error occurred while uploading file: {error}')
            return None
    
    def file_exists(self, file_name: str, folder_id: Optional[str] = None) -> bool:
        """
        Check if a file already exists in Drive.
        
        Args:
            file_name: Name of the file to check
            folder_id: ID of folder to search in (None for root)
        
        Returns:
            True if file exists, False otherwise
        """
        try:
            query = f"name='{file_name}'"
            if folder_id:
                query += f" and '{folder_id}' in parents"
            
            results = self.service.files().list(
                q=query, spaces='drive', fields='files(id)').execute()
            files = results.get('files', [])
            
            return len(files) > 0
        except HttpError as error:
            print(f'An error occurred while checking file: {error}')
            return False
