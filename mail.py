import os, imaplib, smtplib, email
from email.message import EmailMessage
from email.header import decode_header, make_header
from dotenv import load_dotenv

load_dotenv()

USER = os.environ["GMAIL_ADDRESS"]
APP_PW = os.environ["GMAIL_APP_PASSWORD"]

def send_mail(to, subject, body, in_reply_to=None):
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = USER, to, subject
    if in_reply_to:
        msg["In-Reply-To"] = msg["References"] = in_reply_to
    msg.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(USER, APP_PW)
        s.send_message(msg)

def fetch_unread(limit=15):
    M = imaplib.IMAP4_SSL("imap.gmail.com")
    M.login(USER, APP_PW)
    M.select("INBOX")
    _, ids = M.search(None, "UNSEEN")
    out = []
    for i in ids[0].split()[-limit:]:
        _, data = M.fetch(i, "(BODY.PEEK[])")   # PEEK keeps mail unread
        m = email.message_from_bytes(data[0][1])
        body = ""
        if m.is_multipart():
            for p in m.walk():
                if p.get_content_type() == "text/plain":
                    body = p.get_payload(decode=True).decode(errors="ignore")
                    break
        else:
            body = m.get_payload(decode=True).decode(errors="ignore")
        subject = str(make_header(decode_header(m["Subject"] or "")))
        sender = str(make_header(decode_header(m["From"] or "")))
        out.append({"from": sender, "subject": subject,
                    "message_id": m["Message-ID"], "body": body[:3000]})
    M.logout()
    return out