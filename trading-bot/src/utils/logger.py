"""
Secure logging configuration.
Ensures no sensitive data (API keys, credentials) is logged.
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional
import colorlog

# Sensitive patterns to filter from logs
SENSITIVE_PATTERNS = ["api_key", "secret", "password", "token", "apikey", "apisecret"]


class SensitiveDataFilter(logging.Filter):
    """Filter to prevent sensitive data from being logged."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Remove sensitive information from log records."""
        message = record.getMessage()

        for pattern in SENSITIVE_PATTERNS:
            if pattern.lower() in message.lower():
                # Redact sensitive values
                record.msg = "[REDACTED SENSITIVE DATA]"
                record.args = ()

        return True


def setup_logger(
    name: str,
    level: str = "INFO",
    log_file: Optional[str] = None,
) -> logging.Logger:
    """
    Set up a secure logger with file and console handlers.

    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path for logging

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # Add sensitive data filter
    sensitive_filter = SensitiveDataFilter()

    # Console handler with colors
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level.upper()))
    console_handler.addFilter(sensitive_filter)

    # Colored formatter for console
    console_formatter = colorlog.ColoredFormatter(
        "%(log_color)s[%(asctime)s] %(levelname)-8s%(reset)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        log_colors={
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "red,bg_white",
        },
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler (if specified)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10485760,  # 10MB
            backupCount=5,
        )
        file_handler.setLevel(getattr(logging, level.upper()))
        file_handler.addFilter(sensitive_filter)

        file_formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)-8s %(name)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger
