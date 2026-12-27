# logger.py
"""Logger helper — consistent logger construction across the application."""

import logging

_LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def get_logger(name: str) -> logging.Logger:
    """
    Returns a named logger, configuring the root handler on first use.

    Args:
        name: Logger name, typically ``__name__`` of the caller.

    Returns:
        A configured logging.Logger.
    """
    if not logging.getLogger().handlers:
        logging.basicConfig(level=logging.INFO, format=_LOG_FORMAT)
    return logging.getLogger(name)
