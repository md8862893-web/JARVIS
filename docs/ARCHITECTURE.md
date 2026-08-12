# JARVIS Architecture

JARVIS is a modular desktop assistant targeting Windows 10/11, written in
Python 3.11+. Development and tests may run on any OS until OS-specific
automation is introduced in a later phase.

This document is the in-repo orientation for the Phase 0 architecture
summary. Later phases should update the "Current status" section only;
do not restructure the tree to add features that belong to a future phase.

## Current status

**Phase 1 — Project foundation.** Scaffolding only: package layout,
logging, a no-op entry point, and a test harness. No tools, no LLM
calls, no system-control code, and no real configuration logic.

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

Phase 1 implements none of the above.

## Logging

`jarvis.logging_setup.configure_logging()` installs a console handler and
a rotating file handler under `logs/`. Never log credentials, tokens, or
file contents.

## Entry point

```text
python -m jarvis.main
```

Starts, logs `JARVIS foundation initialized`, and exits 0.
