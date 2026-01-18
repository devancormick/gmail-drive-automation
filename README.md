# Gmail to Google Drive Automation

Automation system that processes Gmail emails, labels them with job/quote numbers, saves them as PDFs in Google Drive, downloads external files, and sends Slack notifications for failures.

## Features

- Gmail API integration for email processing
- Automatic job/quote number extraction and labeling
- PDF conversion and storage in Google Drive
- External file download from email links
- Slack notifications for failures
- Scheduled automation (every 5 minutes)

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables (see `.env.example`)

3. Set up Google OAuth2 credentials

4. Configure Slack webhook or bot token

5. Run the automation:
```bash
python src/main.py
```

## Project Structure

```
gmail-drive-automation/
├── src/              # Source code
├── config/           # Configuration files
├── logs/             # Log files
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## Requirements

- Python 3.8+
- Google Cloud Project with Gmail and Drive APIs enabled
- Slack app with webhook or bot token
- OAuth2 credentials for Google APIs
