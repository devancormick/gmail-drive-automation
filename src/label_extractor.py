"""
Extract job/quote numbers from email content.
"""

import re
from typing import Optional, List, Dict


class LabelExtractor:
    """Extract job or quote numbers from email content."""
    
    PATTERNS = [
        r'JOB[-_#]?(\d+)',
        r'QUOTE[-_#]?(\d+)',
        r'Job\s*#?\s*(\d+)',
        r'Quote\s*#?\s*(\d+)',
        r'#(\d+)',
        r'\[JOB-(\d+)\]',
        r'\[QUOTE-(\d+)\]',
    ]
    
    def __init__(self):
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) 
                                  for pattern in self.PATTERNS]
    
    def extract_job_quote_number(self, subject: str, body: str) -> Optional[str]:
        """
        Extract job or quote number from email subject and body.
        
        Args:
            subject: Email subject line
            body: Email body content
        
        Returns:
            Job/quote number if found, None otherwise
        """
        text = f"{subject} {body}"
        
        for pattern in self.compiled_patterns:
            match = pattern.search(text)
            if match:
                return match.group(1) if match.groups() else match.group(0)
        
        return None
    
    def extract_all_numbers(self, subject: str, body: str) -> List[str]:
        """
        Extract all potential job/quote numbers from email.
        
        Args:
            subject: Email subject line
            body: Email body content
        
        Returns:
            List of all found numbers
        """
        text = f"{subject} {body}"
        numbers = []
        
        for pattern in self.compiled_patterns:
            matches = pattern.finditer(text)
            for match in matches:
                number = match.group(1) if match.groups() else match.group(0)
                if number not in numbers:
                    numbers.append(number)
        
        return numbers
    
    def extract_links(self, body: str) -> List[Dict[str, str]]:
        """
        Extract external file download links from email body.
        
        Args:
            body: Email body content
        
        Returns:
            List of dictionaries with link URLs and potential filenames
        """
        url_pattern = re.compile(
            r'https?://[^\s<>"{}|\\^`\[\]]+\.(?:pdf|doc|docx|xls|xlsx|zip|rar|7z|tar|gz)',
            re.IGNORECASE
        )
        
        links = []
        for match in url_pattern.finditer(body):
            url = match.group(0)
            filename = url.split('/')[-1].split('?')[0]
            links.append({'url': url, 'filename': filename})
        
        return links
