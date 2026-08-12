"""FastAPI application factory for the JARVIS local service."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict

from jarvis import __version__
from jarvis.config import get_settings
from jarvis.core.middleware import RequestIDMiddleware


class HealthResponse(BaseModel):
    """Liveness payload. No internals, no settings."""

    model_config = ConfigDict(frozen=True)

    status: str


class StatusResponse(BaseModel):
    """Explicitly enumerated non-sensitive process facts.

    Do not add fields casually. Host, port, paths, and any future
    secret must stay off this response.
    """

    model_config = ConfigDict(frozen=True)

    app_env: str
    debug: bool
    version: str


def create_app() -> FastAPI:
    """Build and return the JARVIS FastAPI application.

    Side-effect-free: does not configure logging, bind a socket, or
    start uvicorn. Safe to call from tests via ``TestClient``.
    """
    application = FastAPI(
        title="JARVIS",
        version=__version__,
        summary="Local desktop-assistant backend",
    )
    application.add_middleware(RequestIDMiddleware)

    @application.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        """Return a minimal liveness indicator."""
        return HealthResponse(status="ok")

    @application.get("/status", response_model=StatusResponse)
    def status() -> StatusResponse:
        """Return a few explicitly chosen non-sensitive fields."""
        settings = get_settings()
        return StatusResponse(
            app_env=settings.app_env,
            debug=settings.debug,
            version=__version__,
        )

    return application
