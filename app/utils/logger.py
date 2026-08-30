import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logger(app):
    """Configure logging for the Flask app with console and file handlers."""

    # Ensure logs directory exists
    if not os.path.exists("logs"):
        os.makedirs("logs")

    # Set base logging level
    app.logger.setLevel(logging.INFO)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
    )
    console_handler.setFormatter(console_formatter)

    # File handler (rotating logs)
    file_handler = RotatingFileHandler(
        "logs/app.log", maxBytes=1024 * 1024 * 5, backupCount=5
    )
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
    )
    file_handler.setFormatter(file_formatter)

    # Avoid duplicate handlers
    if not app.logger.handlers:
        app.logger.addHandler(console_handler)
        app.logger.addHandler(file_handler)

    app.logger.info("Logger initialized with console and file handlers")
