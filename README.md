# SendEmail_AnalyzeEmails

# Email Triage and AI Email Assistant

A Python project that uses Gmail and Google Gemini to summarize and prioritize unread emails, and to draft emails from a user prompt.

## Features

- Fetches up to 15 unread messages from the Gmail Inbox.
- Summarizes each email and assigns a high, medium, or low priority.
- Displays results in a readable table.
- Can draft replies to emails and asks before sending them.
- Can draft a new email from a prompt and asks before sending it.

## How email triage works

The analyzer searches the Inbox for unread messages. It fetches messages with `BODY.PEEK[]`, which does not mark them as read. For each message, it sends the sender, subject, and up to 3,000 characters of the email body to Gemini for analysis.

The results are shown in a table. If Gemini suggests a reply, the program asks whether to send, edit, or skip it.

## Requirements

- Python
- A Google Gemini API key
- A Gmail account with IMAP enabled and a Gmail App Password

## Setup

1. Open a terminal in the project folder.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python analyze_emails.py
   python email_sender.py
   ```
