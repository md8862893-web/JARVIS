"""Tests for the Phase 3 FastAPI service skeleton."""

from __future__ import annotations

import logging
import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from jarvis import __version__
from jarvis.config import get_settings
from jarvis.core import create_app
from jarvis.core.middleware import REQUEST_ID_HEADER


@pytest.fixture(autouse=True)
def _reset_settings_cache() -> Iterator[None]:
    """Avoid leaking env-mutated Settings across tests."""
    yield
    get_settings.cache_clear()


@pytest.fixture
def client() -> TestClient:
    """In-process TestClient — no uvicorn, no real socket."""
    return TestClient(create_app())


def test_create_app_is_callable_without_network() -> None:
    """``create_app()`` returns an app that TestClient can wrap locally."""
    app = create_app()
    assert app.title == "JARVIS"
    with TestClient(app) as test_client:
        assert test_client.get("/health").status_code == 200


def test_health_returns_ok(client: TestClient) -> None:
    """``GET /health`` returns 200 and the liveness body."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_status_returns_approved_fields_only(client: TestClient) -> None:
    """``GET /status`` exposes only the explicitly approved fields."""
    settings = get_settings()
    response = client.get("/status")
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "app_env": settings.app_env,
        "debug": settings.debug,
        "version": __version__,
    }
    assert set(body.keys()) == {"app_env", "debug", "version"}
    for leaked in ("host", "port", "log_level", "log_dir", "model_dump"):
        assert leaked not in body


def test_response_generates_request_id(client: TestClient) -> None:
    """A response without a caller ID still carries a generated UUID."""
    response = client.get("/health")
    request_id = response.headers.get(REQUEST_ID_HEADER)
    assert request_id is not None
    uuid.UUID(request_id)


def test_response_echoes_supplied_request_id(client: TestClient) -> None:
    """A caller-supplied ``X-Request-ID`` is echoed on the response."""
    supplied = "client-correlation-1"
    response = client.get("/health", headers={REQUEST_ID_HEADER: supplied})
    assert response.headers.get(REQUEST_ID_HEADER) == supplied


def test_request_logging_failure_does_not_break_response(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A logging hiccup must not turn a successful request into a 500."""

    def _boom(*args: object, **kwargs: object) -> None:
        raise RuntimeError("simulated logging failure")

    monkeypatch.setattr("jarvis.core.middleware.logger.info", _boom)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_run_warns_when_binding_beyond_loopback(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Non-loopback ``JARVIS_HOST`` logs a warning and still starts uvicorn."""
    monkeypatch.setenv("JARVIS_HOST", "0.0.0.0")
    get_settings.cache_clear()

    captured: dict[str, object] = {}

    def _fake_run(app: object, **kwargs: object) -> None:
        captured["app"] = app
        captured["kwargs"] = kwargs

    monkeypatch.setattr("jarvis.server.uvicorn.run", _fake_run)

    from jarvis.server import run

    with caplog.at_level(logging.WARNING, logger="jarvis.server"):
        run()

    get_settings.cache_clear()
    assert "not a loopback address" in caplog.text
    assert "no authentication layer" in caplog.text
    assert captured["kwargs"]["host"] == "0.0.0.0"
    assert captured["kwargs"]["port"] == 8756


def test_run_logs_error_when_bind_fails(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A bind failure is logged at ERROR and then re-raised."""
    get_settings.cache_clear()

    def _fail(app: object, **kwargs: object) -> None:
        raise OSError("Address already in use")

    monkeypatch.setattr("jarvis.server.uvicorn.run", _fail)

    from jarvis.server import run

    with caplog.at_level(logging.ERROR, logger="jarvis.server"):
        with pytest.raises(OSError, match="Address already in use"):
            run()
    assert "Failed to start JARVIS server" in caplog.text

