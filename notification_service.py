import os
import smtplib
from email.mime.text import MIMEText
from twilio.rest import Client


def send_email(to_address: str, subject: str, body: str):
    """Send email via SMTP."""
    host = os.environ.get("EMAIL_HOST")
    port = int(os.environ.get("EMAIL_PORT", "587"))
    user = os.environ.get("EMAIL_USER")
    password = os.environ.get("EMAIL_PASS")
    if not all([host, port, user, password]):
        raise RuntimeError("Email configuration not set in environment")

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_address

    server = smtplib.SMTP(host, port)
    server.starttls()
    server.login(user, password)
    server.sendmail(user, [to_address], msg.as_string())
    server.quit()
    print(f"Email sent to {to_address}")


def send_sms(phone_number: str, message: str):
    """Send SMS via Twilio."""
    account_sid = os.environ.get("TWILIO_ACCOUNT_SID")
    auth_token = os.environ.get("TWILIO_AUTH_TOKEN")
    from_number = os.environ.get("TWILIO_PHONE_NUMBER")
    
    if not all([account_sid, auth_token, from_number]):
        raise RuntimeError("Twilio configuration not set in environment")
    
    client = Client(account_sid, auth_token)
    msg = client.messages.create(
        body=message,
        from_=from_number,
        to=phone_number
    )
    print(f"SMS sent to {phone_number}: {msg.sid}")


def send_whatsapp(phone_number: str, message: str):
    """Send WhatsApp via Twilio."""
    account_sid = os.environ.get("TWILIO_ACCOUNT_SID")
    auth_token = os.environ.get("TWILIO_AUTH_TOKEN")
    from_whatsapp = os.environ.get("TWILIO_WHATSAPP_NUMBER")
    
    if not all([account_sid, auth_token, from_whatsapp]):
        raise RuntimeError("Twilio WhatsApp configuration not set in environment")
    
    # Ensure phone number is in E.164 format (e.g., +1234567890)
    if not phone_number.startswith("+"):
        phone_number = "+" + phone_number
    
    client = Client(account_sid, auth_token)
    msg = client.messages.create(
        body=message,
        from_=f"whatsapp:{from_whatsapp}",
        to=f"whatsapp:{phone_number}"
    )
    print(f"WhatsApp sent to {phone_number}: {msg.sid}")


def send_notification(contact: str, method: str, subject: str = "", body: str = ""):
    """
    Send notification via specified method.
    
    Args:
        contact: Email address, phone number, or WhatsApp number
        method: 'email', 'sms', or 'whatsapp'
        subject: Email subject (required for email)
        body: Message body/content
    """
    if method == "email":
        send_email(contact, subject, body)
    elif method == "sms":
        send_sms(contact, body)
    elif method == "whatsapp":
        send_whatsapp(contact, body)
    else:
        raise ValueError(f"Unknown notification method: {method}")
