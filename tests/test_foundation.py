"""Sanity tests for the Phase 1 JARVIS foundation."""

from __future__ import annotations

import importlib
import logging
from pathlib import Path

import pytest

from jarvis.logging_setup import configure_logging


def test_configure_logging_does_not_raise() -> None:
    """``configure_logging`` can be called without raising."""
    configure_logging()


def test_configure_logging_is_idempotent() -> None:
    """Calling ``configure_logging`` twice must not raise or duplicate handlers."""
    configure_logging()
    handler_count = len(logging.getLogger().handlers)
    configure_logging()
    assert len(logging.getLogger().handlers) == handler_count


def test_configure_logging_writes_to_log_file() -> None:
    """A rotating log file under ``logs/`` receives emitted records."""
    configure_logging()
    marker = "foundation test log line"
    logging.getLogger("jarvis.test").info(marker)
    for handler in logging.getLogger().handlers:
        handler.flush()

    log_file = Path(__file__).resolve().parents[1] / "logs" / "jarvis.log"
    assert log_file.is_file()
    assert marker in log_file.read_text(encoding="utf-8")


def test_jarvis_main_is_importable() -> None:
    """The ``jarvis.main`` module is importable."""
    module = importlib.import_module("jarvis.main")
    assert module is not None


def test_main_returns_zero() -> None:
    """The foundation entry point completes successfully."""
    from jarvis.main import main

    assert main() == 0


def test_main_returns_nonzero_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    """Unhandled startup exceptions are logged and produce a non-zero exit code."""
    from jarvis import main as main_module

    def _boom() -> None:
        raise RuntimeError("simulated startup failure")

    monkeypatch.setattr(main_module, "configure_logging", _boom)
    assert main_module.main() == 1
