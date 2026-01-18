"""
Slack notification service for error reporting.
"""

import requests
from typing import Dict, Optional, List
from datetime import datetime


class SlackNotifier:
    """Send notifications to Slack channel."""
    
    def __init__(self, webhook_url: Optional[str] = None, 
                 bot_token: Optional[str] = None,
                 channel: str = '#automation-errors'):
        self.webhook_url = webhook_url
        self.bot_token = bot_token
        self.channel = channel
        
        if not webhook_url and not bot_token:
            raise ValueError("Either webhook_url or bot_token must be provided")
    
    def send_error_notification(self, error_type: str, error_message: str,
                               context: Optional[Dict] = None):
        """
        Send error notification to Slack.
        
        Args:
            error_type: Type of error (e.g., "Email Processing", "PDF Generation")
            error_message: Error message or description
            context: Additional context information
        """
        message = self._format_error_message(error_type, error_message, context)
        
        if self.webhook_url:
            self._send_via_webhook(message)
        elif self.bot_token:
            self._send_via_bot(message)
    
    def _format_error_message(self, error_type: str, error_message: str,
                             context: Optional[Dict]) -> Dict:
        """Format error message for Slack."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"⚠️ Automation Error: {error_type}",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Error:*\n```{error_message}```"
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*Time:*\n{timestamp}"
                    }
                ]
            }
        ]
        
        if context:
            context_text = "\n".join([f"*{k}:* {v}" for k, v in context.items()])
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Context:*\n{context_text}"
                }
            })
        
        return {"blocks": blocks}
    
    def _send_via_webhook(self, message: Dict):
        """Send message via Slack webhook."""
        try:
            response = requests.post(self.webhook_url, json=message, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Failed to send Slack notification via webhook: {e}")
    
    def _send_via_bot(self, message: Dict):
        """Send message via Slack bot API."""
        try:
            url = "https://slack.com/api/chat.postMessage"
            headers = {
                "Authorization": f"Bearer {self.bot_token}",
                "Content-Type": "application/json"
            }
            payload = {
                "channel": self.channel,
                **message
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Failed to send Slack notification via bot: {e}")
