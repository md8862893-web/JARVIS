# JARVIS Architecture

JARVIS is a modular desktop assistant targeting Windows 10/11, written in
Python 3.11+. Development and tests may run on any OS until OS-specific
automation is introduced in a later phase.

This document is the in-repo orientation for the Phase 0 architecture
summary. Later phases should update the "Current status" section only;
do not restructure the tree to add features that belong to a future phase.

## Current status

**Phase 3 — Core backend application skeleton.** A FastAPI local
service (`create_app()`), request-ID middleware, `/health` and
`/status`, and `python -m jarvis.server`. No tools, no permission
system, no LLM calls, and no persisted conversation state.

## Phased roadmap

| Phase | Scope | Package |
|-------|--------|---------|
| 0 | Architecture definition | `docs/ARCHITECTURE.md` |
| 1 | Repository scaffolding, logging, entry point, tests | `jarvis` |
| 2 | Configuration system | `jarvis.config` |
| 3 | Core backend / FastAPI service layer | `jarvis.core` (this phase) |
| 4 | Permission and safety layer | (added in Phase 4) |
| 5+ | Tool-based agent system | `jarvis.tools` |
| 12 | LLM integration | (added in Phase 12) |

Placeholder packages created in Phase 1 exist so later phases have a
stable location to build into.

## Target runtime shape

- Modular backend with a FastAPI service layer (Phase 3).
- Permission and safety checks before any privileged action (Phase 4).
- Tool-based agent system (Phase 5+).
- LLM integration as a late, isolated concern (Phase 12).

Phase 3 implements the FastAPI service layer only. Permission checks,
tools, and LLM integration are still later phases.

## Configuration

`jarvis.config.get_settings()` returns a cached `Settings` instance.
`jarvis.config.get_repo_root()` is the only supported way to locate the
repository root (walks up to `pyproject.toml`). Do not log
`settings.model_dump()` — that would leak secrets added in later phases.

## Logging

`jarvis.logging_setup.configure_logging()` installs a console handler
(level from `Settings.log_level`, default INFO) and a rotating file
handler under `Settings.log_dir` (default `logs/`, always DEBUG). Never
log credentials, tokens, or file contents.

## HTTP service

`jarvis.core.create_app()` is side-effect-free. `python -m jarvis.server`
configures logging and serves it with uvicorn on `Settings.host` /
`Settings.port` (default `127.0.0.1:8756`). Non-loopback binds log a
WARNING; they are not blocked.

`GET /health` returns `{"status": "ok"}`. `GET /status` returns only
`app_env`, `debug`, and `version`. Each response carries `X-Request-ID`.

## Entry points

```text
python -m jarvis.main      # Phase 1 smoke test: log and exit 0
python -m jarvis.server    # Phase 3 local HTTP service
```
