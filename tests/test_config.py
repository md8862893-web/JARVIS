"""Tests for the Phase 2 configuration system."""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from pydantic import ValidationError

from jarvis.config import Settings, get_repo_root, get_settings


@pytest.fixture
def fresh_settings(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Clear ``JARVIS_`` env vars and the settings cache around each test."""
    for key in list(os.environ):
        if key.startswith("JARVIS_"):
            monkeypatch.delenv(key, raising=False)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_get_settings_returns_defaults(fresh_settings: None) -> None:
    """``get_settings()`` uses documented defaults when nothing is overridden."""
    settings = get_settings()
    assert settings.app_env == "development"
    assert settings.debug is False
    assert settings.log_level == "INFO"
    assert settings.log_dir == get_repo_root() / "logs"
    assert settings.host == "127.0.0.1"
    assert settings.port == 8756


def test_environment_variables_override_defaults(
    fresh_settings: None,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """``JARVIS_`` environment variables change the resulting ``Settings``."""
    monkeypatch.setenv("JARVIS_LOG_LEVEL", "WARNING")
    monkeypatch.setenv("JARVIS_APP_ENV", "production")
    monkeypatch.setenv("JARVIS_DEBUG", "true")
    monkeypatch.setenv("JARVIS_LOG_DIR", str(tmp_path / "custom-logs"))

    get_settings.cache_clear()
    settings = get_settings()

    assert settings.log_level == "WARNING"
    assert settings.app_env == "production"
    assert settings.debug is True
    assert settings.log_dir == tmp_path / "custom-logs"


def test_invalid_log_level_raises(
    fresh_settings: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An unknown ``JARVIS_LOG_LEVEL`` raises a validation error."""
    monkeypatch.setenv("JARVIS_LOG_LEVEL", "NOTALEVEL")
    get_settings.cache_clear()
    with pytest.raises(ValidationError, match="NOTALEVEL"):
        get_settings()


def test_get_repo_root_contains_pyproject() -> None:
    """``get_repo_root()`` returns the directory that holds ``pyproject.toml``."""
    root = get_repo_root()
    assert (root / "pyproject.toml").is_file()


def test_log_level_is_case_insensitive(fresh_settings: None) -> None:
    """Level names are accepted case-insensitively and stored in uppercase."""
    settings = Settings(log_level="debug")
    assert settings.log_level == "DEBUG"


def test_host_and_port_env_override(
    fresh_settings: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """``JARVIS_HOST`` and ``JARVIS_PORT`` change the bind settings."""
    monkeypatch.setenv("JARVIS_HOST", "localhost")
    monkeypatch.setenv("JARVIS_PORT", "9001")
    get_settings.cache_clear()
    settings = get_settings()
    assert settings.host == "localhost"
    assert settings.port == 9001


def test_port_out_of_range_raises(
    fresh_settings: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A privileged or oversized ``JARVIS_PORT`` is rejected."""
    monkeypatch.setenv("JARVIS_PORT", "80")
    get_settings.cache_clear()
    with pytest.raises(ValidationError):
        get_settings()


def test_missing_env_file_is_not_an_error(
    fresh_settings: None,
    tmp_path: Path,
) -> None:
    """A missing ``.env`` file must not prevent ``Settings`` from loading."""
    env_file = tmp_path / ".env"
    assert not env_file.exists()
    settings = Settings(_env_file=env_file)
    assert settings.log_level == "INFO"


def test_main_console_respects_debug_log_level() -> None:
    """A fresh process with ``JARVIS_LOG_LEVEL=DEBUG`` emits DEBUG on the console."""
    env = os.environ.copy()
    env["JARVIS_LOG_LEVEL"] = "DEBUG"
    result = subprocess.run(
        [sys.executable, "-m", "jarvis.main"],
        cwd=get_repo_root(),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    console = result.stdout + result.stderr
    assert "Logging handlers configured" in console
    assert "JARVIS foundation initialized" in console
