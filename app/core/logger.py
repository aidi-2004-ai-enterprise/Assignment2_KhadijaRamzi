# logger.py

# Import Libraries
import os
import logging
from logging.handlers import RotatingFileHandler

# Configure Logging
def configure_logging(name: str = "penguin-api") -> logging.Logger:
    # Configure to file and console
    logs_dir = os.path.join(os.path.dirname(__file__), "..", "logs")
    logs_dir = os.path.abspath(logs_dir)
    os.makedirs(logs_dir, exist_ok=True)
    log_path = os.path.join(logs_dir, "app.log")

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.propagate = False  # avoid double logging if root handlers exist

    # Clear existing handlers
    if logger.handlers:
        logger.handlers.clear()

    # File handler
    file_handler = RotatingFileHandler(log_path, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    file_handler.setLevel(logging.INFO)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    fmt = logging.Formatter(
        "%(asctime)s %(levelname)s [%(name)s] %(filename)s:%(lineno)d - %(message)s"
    )
    file_handler.setFormatter(fmt)
    console_handler.setFormatter(fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger
