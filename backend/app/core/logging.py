"""
Logging configuration setup for production-ready application monitoring.
"""

import logging
import sys
from app.core.config import settings


def setup_logging() -> logging.Logger:
    """
    Configures stream logging with standard output formatting.
    """
    logger = logging.getLogger("ai_content_agent")
    log_level = logging.DEBUG if settings.DEBUG else logging.INFO
    logger.setLevel(log_level)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(log_level)
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d] - %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


logger = setup_logging()
