"""Application logging configuration."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


LOG_DIR_NAME = "logs"
LOG_FILE_NAME = "trading.log"


def configure_logging(project_root: Path) -> logging.Logger:
    """Configure and return the application logger.

    Parameters
    ----------
    project_root:
        Root directory of the project where the logs folder should exist.
    """

    logger = logging.getLogger("trading_bot")
    if logger.handlers:
        return logger

    log_dir = project_root / LOG_DIR_NAME
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / LOG_FILE_NAME

    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=1_048_576,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
