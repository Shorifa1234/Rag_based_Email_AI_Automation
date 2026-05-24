import base64
from email.mime.text import MIMEText
from googleapiclient.discovery import build


def send_reply(service, original_email: dict, reply_text: str):
    """Customer কে reply পাঠাও"""

    # Sender এর email address বের করো
    sender_email = original_email["sender"]
    if "<" in sender_email:
        sender_email = sender_email.split("<")[1].replace(">", "").strip()

    # Email তৈরি করো
    message = MIMEText(reply_text)
    message["to"]      = sender_email
    message["subject"] = "Re: " + original_email["subject"]

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

    # পাঠাও
    service.users().messages().send(
        userId="me",
        body={"raw": raw}
    ).execute()

    print(f"✅ Reply পাঠানো হয়েছে → {sender_email}")