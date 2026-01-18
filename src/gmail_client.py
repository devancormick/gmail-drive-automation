"""
Gmail API client for fetching and processing emails.
"""

import os
from typing import List, Dict, Optional
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


class GmailClient:
    """Client for interacting with Gmail API."""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
              'https://www.googleapis.com/auth/gmail.modify']
    
    def __init__(self, credentials_file: str = 'credentials.json', 
                 token_file: str = 'token.json'):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2."""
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
        
        self.service = build('gmail', 'v1', credentials=creds)
    
    def get_unprocessed_emails(self, query: str = 'is:unread') -> List[Dict]:
        """
        Fetch unprocessed emails from Gmail.
        
        Args:
            query: Gmail search query (default: unread emails)
        
        Returns:
            List of email message objects
        """
        try:
            results = self.service.users().messages().list(
                userId='me', q=query).execute()
            messages = results.get('messages', [])
            
            email_list = []
            for msg in messages:
                message = self.service.users().messages().get(
                    userId='me', id=msg['id']).execute()
                email_list.append(message)
            
            return email_list
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def apply_label(self, message_id: str, label_ids: List[str]):
        """
        Apply labels to an email.
        
        Args:
            message_id: Gmail message ID
            label_ids: List of label IDs to apply
        """
        try:
            self.service.users().messages().modify(
                userId='me', id=message_id,
                body={'addLabelIds': label_ids}).execute()
        except HttpError as error:
            print(f'An error occurred while labeling: {error}')
            raise
    
    def create_label(self, label_name: str) -> Optional[str]:
        """
        Create a new Gmail label.
        
        Args:
            label_name: Name of the label to create
        
        Returns:
            Label ID if successful, None otherwise
        """
        try:
            label_object = {
                'name': label_name,
                'labelListVisibility': 'labelShow',
                'messageListVisibility': 'show'
            }
            label = self.service.users().labels().create(
                userId='me', body=label_object).execute()
            return label['id']
        except HttpError as error:
            if error.resp.status == 409:  # Label already exists
                labels = self.service.users().labels().list(userId='me').execute()
                for label in labels.get('labels', []):
                    if label['name'] == label_name:
                        return label['id']
            print(f'An error occurred while creating label: {error}')
            return None
    
    def get_message_content(self, message_id: str) -> Dict:
        """
        Get full message content including body and attachments.
        
        Args:
            message_id: Gmail message ID
        
        Returns:
            Message object with full content
        """
        try:
            message = self.service.users().messages().get(
                userId='me', id=message_id, format='full').execute()
            return message
        except HttpError as error:
            print(f'An error occurred: {error}')
            raise
