"""Logging configuration for JARVIS.

Security: never log credentials, tokens, API keys, passwords, full file
contents, or other sensitive data. Handlers write only to the local
console and to a rotating file under the configured log directory
(default ``<repo>/logs``). That path does not require elevated
permissions.

Defaults for console level and log directory come from
:func:`jarvis.config.get_settings`. Do not log a full ``Settings`` dump.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from jarvis.config import get_repo_root, get_settings

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
_MAX_BYTES = 1_048_576  # 1 MiB
_BACKUP_COUNT = 5
_LOG_FILE_NAME = "jarvis.log"

_configured = False


def _resolve_log_dir(log_dir: Path) -> Path:
    """Return an absolute log directory, resolving relatives against the repo root."""
    if log_dir.is_absolute():
        return log_dir
    return get_repo_root() / log_dir


def configure_logging(
    log_level: str | None = None,
    log_dir: str | Path | None = None,
) -> None:
    """Configure console and rotating-file logging for this process.

    Safe to call more than once: subsequent calls are no-ops so handlers
    are not duplicated. Called with no arguments, behaviour matches
    Phase 1: console INFO, file DEBUG, ``<repo>/logs/jarvis.log``.

    Args:
        log_level: Console handler level. Defaults to ``Settings.log_level``.
        log_dir: Directory for the rotating log file. Defaults to
            ``Settings.log_dir``. Relative paths are resolved against
            the repository root.
    """
    global _configured
    if _configured:
        return

    settings = get_settings()
    resolved_level = settings.log_level if log_level is None else log_level
    resolved_dir = (
        settings.log_dir if log_dir is None else _resolve_log_dir(Path(log_dir))
    )

    resolved_dir.mkdir(parents=True, exist_ok=True)
    log_file = resolved_dir / _LOG_FILE_NAME

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(resolved_level)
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
    logging.getLogger(__name__).debug("Logging handlers configured")
