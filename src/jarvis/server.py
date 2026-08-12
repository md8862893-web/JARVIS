"""HTTP server entrypoint for the JARVIS local service.

Start with ``python -m jarvis.server``. This module is the long-running
process; ``jarvis.main`` remains the Phase 1 smoke-test entry and must
not be repurposed.
"""

from __future__ import annotations

import ipaddress
import logging

import uvicorn

from jarvis.config import get_settings
from jarvis.core import create_app
from jarvis.logging_setup import configure_logging

logger = logging.getLogger("jarvis.server")

_LOOPBACK_HOSTNAMES = frozenset({"localhost", "localhost."})


def is_loopback_host(host: str) -> bool:
    """Return True if *host* is a loopback address or hostname.

    Used to decide whether a non-localhost bind should emit a warning.
    ``0.0.0.0`` and ``::`` are intentionally not loopback.
    """
    candidate = host.strip().lower()
    if candidate.startswith("[") and candidate.endswith("]"):
        candidate = candidate[1:-1]
    if candidate in _LOOPBACK_HOSTNAMES:
        return True
    try:
        return ipaddress.ip_address(candidate).is_loopback
    except ValueError:
        return False


def run() -> None:
    """Configure logging and serve :func:`jarvis.core.create_app` via uvicorn.

    Bind failures (for example port already in use) are logged at ERROR
    with a traceback and then re-raised so the process exits non-zero.
    """
    configure_logging()
    settings = get_settings()
    logger.info(
        "Starting JARVIS server on %s:%s",
        settings.host,
        settings.port,
    )
    if not is_loopback_host(settings.host):
        logger.warning(
            "JARVIS is binding to %s, which is not a loopback address. "
            "There is no authentication layer yet; the service will be "
            "reachable beyond this machine.",
            settings.host,
        )

    try:
        uvicorn.run(
            create_app(),
            host=settings.host,
            port=settings.port,
            log_config=None,
        )
    except Exception:
        logger.exception(
            "Failed to start JARVIS server on %s:%s",
            settings.host,
            settings.port,
        )
        raise


if __name__ == "__main__":
    run()
