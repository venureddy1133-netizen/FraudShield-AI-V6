"""Structured logging configuration for FraudShield AI V6."""

import logging
import sys


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure root application logger cleanly without duplicating handlers."""
    logger = logging.getLogger("fraudshield")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(level)
    return logger


logger = setup_logging()
