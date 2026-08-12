"""Logging configuration for JARVIS.

Security: never log credentials, tokens, API keys, passwords, full file
contents, or other sensitive data. Handlers write only to the local
console and to a rotating file under the repository ``logs/`` directory.
That path is relative to the project root and does not require elevated
permissions.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
_MAX_BYTES = 1_048_576  # 1 MiB
_BACKUP_COUNT = 5
_LOG_FILE_NAME = "jarvis.log"

_configured = False


def _project_root() -> Path:
    """Return the repository root directory.

    This module lives at ``src/jarvis/logging_setup.py``, so the project
    root is two parents above the package directory.
    """
    return Path(__file__).resolve().parents[2]


def configure_logging() -> None:
    """Configure console and rotating-file logging for this process.

    Safe to call more than once: subsequent calls are no-ops so handlers
    are not duplicated. Log files are written to ``<repo>/logs/jarvis.log``.
    """
    global _configured
    if _configured:
        return

    log_dir = _project_root() / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / _LOG_FILE_NAME

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=_MAX_BYTES,
        backupCount=_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    _configured = True
