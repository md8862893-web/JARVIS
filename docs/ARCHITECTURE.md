# JARVIS Architecture

JARVIS is a modular desktop assistant targeting Windows 10/11, written in
Python 3.11+. Development and tests may run on any OS until OS-specific
automation is introduced in a later phase.

This document is the in-repo orientation for the Phase 0 architecture
summary. Later phases should update the "Current status" section only;
do not restructure the tree to add features that belong to a future phase.

## Current status

**Phase 2 — Configuration and environment.** Typed settings via
`pydantic-settings`, loaded from `JARVIS_`-prefixed environment
variables and an optional repo-root `.env`. Logging defaults come from
`Settings`. No FastAPI, no tools, no LLM calls, and no system-control
code.

## Phased roadmap

| Phase | Scope | Package |
|-------|--------|---------|
| 0 | Architecture definition | `docs/ARCHITECTURE.md` |
| 1 | Repository scaffolding, logging, entry point, tests | `jarvis` (this phase) |
| 2 | Configuration system | `jarvis.config` |
| 3 | Core backend / FastAPI service layer | `jarvis.core` |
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

Phase 2 implements none of the above.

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

## Entry point

```text
python -m jarvis.main
```

Starts, logs `JARVIS foundation initialized`, and exits 0.
