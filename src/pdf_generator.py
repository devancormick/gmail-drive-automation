"""
Convert emails to PDF format.
"""

from typing import Dict
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch


class PDFGenerator:
    """Generate PDF files from email content."""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
    
    def _setup_styles(self):
        """Setup custom paragraph styles."""
        self.styles.add(ParagraphStyle(
            name='EmailSubject',
            parent=self.styles['Heading1'],
            fontSize=14,
            textColor='#333333',
            spaceAfter=12,
        ))
        self.styles.add(ParagraphStyle(
            name='EmailMetadata',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor='#666666',
            spaceAfter=12,
        ))
        self.styles.add(ParagraphStyle(
            name='EmailBody',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor='#000000',
            spaceAfter=6,
        ))
    
    def generate_pdf(self, email_data: Dict, output_path: str):
        """
        Generate PDF file from email data.
        
        Args:
            email_data: Dictionary containing email information
            output_path: Path where PDF will be saved
        """
        doc = SimpleDocTemplate(output_path, pagesize=letter,
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=18)
        
        story = []
        
        # Subject
        subject = email_data.get('subject', 'No Subject')
        story.append(Paragraph(subject, self.styles['EmailSubject']))
        story.append(Spacer(1, 0.2*inch))
        
        # Metadata
        metadata_lines = []
        if 'from' in email_data:
            metadata_lines.append(f"From: {email_data['from']}")
        if 'to' in email_data:
            metadata_lines.append(f"To: {email_data['to']}")
        if 'date' in email_data:
            metadata_lines.append(f"Date: {email_data['date']}")
        if 'job_quote_number' in email_data:
            metadata_lines.append(f"Job/Quote Number: {email_data['job_quote_number']}")
        
        for line in metadata_lines:
            story.append(Paragraph(line, self.styles['EmailMetadata']))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Body
        body = email_data.get('body', 'No content')
        # Clean HTML tags if present (basic cleaning)
        body = self._clean_html(body)
        # Split into paragraphs
        paragraphs = body.split('\n\n')
        for para in paragraphs:
            if para.strip():
                story.append(Paragraph(para.strip().replace('\n', '<br/>'), 
                                     self.styles['EmailBody']))
                story.append(Spacer(1, 0.1*inch))
        
        doc.build(story)
    
    def _clean_html(self, text: str) -> str:
        """Basic HTML tag removal."""
        import re
        clean = re.compile('<.*?>')
        return re.sub(clean, '', text)
