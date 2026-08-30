from flask import current_app, render_template
from flask_mail import Mail, Message

mail = Mail()

def init_mail(app):
    """Initialize Flask-Mail with the given app."""
    mail.init_app(app)


def send_email(subject, recipients, body=None, template_name=None, context=None,
               sender=None, attachments=None):
    """
    Send an email notification with optional HTML/text templates.

    Args:
        subject (str): Email subject line.
        recipients (list): List of recipient email addresses.
        body (str, optional): Plain text body of the email.
        template_name (str, optional): Name of the email template (without extension).
        context (dict, optional): Context variables for rendering templates.
        sender (str, optional): Custom sender email. Defaults to MAIL_USERNAME.
        attachments (list, optional): List of (filename, data, mimetype) tuples.
    """
    # Render templates if provided
    html = None
    if template_name:
        html = render_template(f"emails/{template_name}.html", **(context or {}))
        body = render_template(f"emails/{template_name}.txt", **(context or {}))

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
