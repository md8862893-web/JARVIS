"""HTTP request-correlation middleware (session scaffold).

Assigns a per-request ID and logs a single summary line. This is not
persisted conversation memory (Phase 14) and not a permission flow
(Phase 4) — only request-level correlation for the local HTTP service.
"""

from __future__ import annotations

import logging
import time
import uuid

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger("jarvis.core.middleware")

REQUEST_ID_HEADER = "X-Request-ID"
_MAX_REQUEST_ID_LENGTH = 128


def _resolve_request_id(headers: Headers) -> str:
    """Return a caller-supplied request ID or a new UUID4.

    Empty or overly long values are ignored so a hostile header cannot
    bloat logs or response headers.
    """
    provided = headers.get(REQUEST_ID_HEADER)
    if provided is None:
        return str(uuid.uuid4())
    candidate = provided.strip()
    if not candidate or len(candidate) > _MAX_REQUEST_ID_LENGTH:
        return str(uuid.uuid4())
    return candidate


class RequestIDMiddleware:
    """Generate or propagate ``X-Request-ID`` and log one line per request.

    Logging failures are swallowed so a handler hiccup cannot turn an
    otherwise successful response into a 500.
    """

    def __init__(self, app: ASGIApp) -> None:
        """Wrap the next ASGI application.

        Args:
            app: The downstream ASGI app.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Handle a single ASGI connection.

        Non-HTTP scopes (lifespan, and later WebSocket) pass through
        unchanged so this middleware stays safe to keep in front of
        future transports.
        """
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = _resolve_request_id(Headers(scope=scope))
        state = scope.setdefault("state", {})
        if isinstance(state, dict):
            state["request_id"] = request_id

        started = time.perf_counter()
        status_code = 500

        async def send_wrapper(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                headers = MutableHeaders(scope=message)
                headers[REQUEST_ID_HEADER] = request_id
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            duration_ms = (time.perf_counter() - started) * 1000.0
            try:
                logger.info(
                    "request method=%s path=%s status=%s duration_ms=%.1f request_id=%s",
                    scope.get("method"),
                    scope.get("path"),
                    status_code,
                    duration_ms,
                    request_id,
                )
            except Exception:
                pass
