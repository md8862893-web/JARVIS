"""Typed, validated application settings for JARVIS.

Values are loaded from environment variables (``JARVIS_`` prefix) and
an optional ``.env`` file at the repository root. A missing ``.env``
is not an error; defaults are used.

Do not log a full dump of ``Settings`` (for example
``settings.model_dump()``). That pattern becomes a secret leak as soon
as a later phase adds an API key or credential field.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from jarvis.config.paths import get_repo_root

_VALID_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


class Settings(BaseSettings):
    """Process configuration loaded from the environment and optional ``.env``.

    Attributes:
        app_env: Deployment environment name.
        debug: Feature flag for verbose / developer behaviour.
        log_level: Console log level name (file logging stays DEBUG).
        log_dir: Directory for rotating log files.
        host: HTTP bind address. Defaults to loopback only.
        port: HTTP bind port in the 1024–65535 range.
    """

    model_config = SettingsConfigDict(
        env_prefix="JARVIS_",
        env_file=get_repo_root() / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    debug: bool = False
    log_level: str = "INFO"
    log_dir: Path = Field(default_factory=lambda: get_repo_root() / "logs")
    host: str = "127.0.0.1"
    port: int = Field(default=8756, ge=1024, le=65535)

    @field_validator("log_level", mode="before")
    @classmethod
    def validate_log_level(cls, value: object) -> str:
        """Normalize and reject unknown logging level names.

        Names are matched case-insensitively. Invalid values raise
        ``ValueError`` (wrapped by Pydantic as a validation error)
        rather than falling back to a default.
        """
        if not isinstance(value, str):
            raise ValueError(
                f"log_level must be a string, got {type(value).__name__}."
            )
        normalized = value.strip().upper()
        if normalized not in _VALID_LOG_LEVELS:
            allowed = ", ".join(_VALID_LOG_LEVELS)
            raise ValueError(
                f"Invalid log level {value!r}. Must be one of: {allowed}."
            )
        return normalized

    @field_validator("log_dir", mode="after")
    @classmethod
    def resolve_log_dir(cls, value: Path) -> Path:
        """Resolve a relative log directory against the repository root."""
        if value.is_absolute():
            return value
        return get_repo_root() / value

    @field_validator("host")
    @classmethod
    def validate_host(cls, value: str) -> str:
        """Reject an empty bind address."""
        host = value.strip()
        if not host:
            raise ValueError("host must be a non-empty bind address.")
        return host


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached process-wide :class:`Settings` instance.

    The environment is parsed on the first call only. After changing
    environment variables (for example in tests), call
    ``get_settings.cache_clear()`` so the next call reloads.
    """
    return Settings()
