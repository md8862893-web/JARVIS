"""JARVIS process entry point (Phase 1 foundation).

Starts the process, writes a startup log line, and exits. No tools,
network calls, or configuration logic run in this phase.
"""

from __future__ import annotations

import logging
import sys

from jarvis.logging_setup import configure_logging

logger = logging.getLogger("jarvis.main")


def main() -> int:
    """Initialize logging, record a startup message, and exit.

    Returns:
        ``0`` on success. Any unhandled exception is logged at ERROR
        with a traceback and results in a return value of ``1``.
    """
    try:
        configure_logging()
        logger.info("JARVIS foundation initialized")
        return 0
    except Exception:
        logger.exception("Unhandled exception during JARVIS startup")
        return 1


if __name__ == "__main__":
    sys.exit(main())
