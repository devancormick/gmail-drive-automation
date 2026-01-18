"""
Download files from external links.
"""

import os
import requests
from typing import Dict, Optional
from urllib.parse import urlparse
import time


class FileDownloader:
    """Download files from external URLs."""
    
    def __init__(self, download_dir: str = 'downloads', timeout: int = 30):
        self.download_dir = download_dir
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        os.makedirs(self.download_dir, exist_ok=True)
    
    def download_file(self, url: str, filename: Optional[str] = None,
                     max_retries: int = 3) -> Optional[str]:
        """
        Download a file from a URL.
        
        Args:
            url: URL of the file to download
            filename: Local filename (auto-generated if None)
            max_retries: Maximum number of retry attempts
        
        Returns:
            Local file path if successful, None otherwise
        """
        if not filename:
            filename = self._extract_filename(url)
        
        file_path = os.path.join(self.download_dir, filename)
        
        for attempt in range(max_retries):
            try:
                response = self.session.get(url, stream=True, timeout=self.timeout)
                response.raise_for_status()
                
                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                
                # Verify file was downloaded
                if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
                    return file_path
                else:
                    raise Exception("Downloaded file is empty or missing")
            
            except requests.exceptions.RequestException as e:
                print(f"Download attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    return None
            except Exception as e:
                print(f"Error downloading file: {e}")
                if os.path.exists(file_path):
                    os.remove(file_path)
                return None
        
        return None
    
    def _extract_filename(self, url: str) -> str:
        """
        Extract filename from URL.
        
        Args:
            url: URL to extract filename from
        
        Returns:
            Filename
        """
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path)
        
        if not filename or '.' not in filename:
            filename = f"downloaded_file_{int(time.time())}"
        
        return filename
    
    def download_multiple_files(self, links: List[Dict[str, str]]) -> List[str]:
        """
        Download multiple files from a list of links.
        
        Args:
            links: List of dictionaries with 'url' and 'filename' keys
        
        Returns:
            List of local file paths
        """
        downloaded_files = []
        
        for link in links:
            url = link.get('url')
            filename = link.get('filename')
            
            if not url:
                continue
            
            file_path = self.download_file(url, filename)
            if file_path:
                downloaded_files.append(file_path)
        
        return downloaded_files
    
    def cleanup(self, file_path: str):
        """
        Remove a downloaded file.
        
        Args:
            file_path: Path to file to remove
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Error cleaning up file: {e}")
