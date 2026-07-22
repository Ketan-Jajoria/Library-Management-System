from flask import current_app
from flask_mail import Mail, Message

mail = Mail()

def init_mail(app):
    """Initialize Flask-Mail with the given app."""
    mail.init_app(app)

def send_email(subject, recipients, body, sender=None, html=None, attachments=None):
    """
    Send an email notification.

    Args:
        subject (str): Email subject line.
        recipients (list): List of recipient email addresses.
        body (str): Plain text body of the email.
        sender (str, optional): Custom sender email. Defaults to MAIL_USERNAME.
        html (str, optional): HTML body for rich formatting.
        attachments (list, optional): List of (filename, data, mimetype) tuples.
    """
    msg = Message(
        subject,
        recipients=recipients,
        sender=sender or current_app.config.get("MAIL_USERNAME"),
        body=body,
        html=html
    )

    # Attach files if provided
    if attachments:
        for filename, data, mimetype in attachments:
            msg.attach(filename, mimetype, data)

    try:
        mail.send(msg)
        current_app.logger.info(f"Email sent successfully to {recipients}")
        return True
    except Exception as e:
        current_app.logger.error(f"Email sending failed: {e}")
        return False
