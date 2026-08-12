# JARVIS

Desktop assistant for Windows 10/11. This repository is in **Phase 3 —
core backend application skeleton**: a local FastAPI service with typed
settings, logging, and tests. There are no tools, no LLM calls, and no
system-control code yet.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the phased roadmap.

## Requirements

- Python 3.11 or newer
- A virtual environment (recommended)

## Setup

From the repository root:

```bash
python -m venv .venv
```

Activate the environment:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows (cmd)
.venv\Scripts\activate.bat

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

Install the package in editable mode with development dependencies
(runtime: `pydantic-settings`, `fastapi`, `uvicorn`; dev: `pytest`,
`httpx`):

```bash
pip install -e ".[dev]"
```

## Run

Foundation smoke test (logs a startup line and exits `0`):

```bash
python -m jarvis.main
```

Local HTTP service (default `127.0.0.1:8756`):

```bash
python -m jarvis.server
```

```bash
curl http://127.0.0.1:8756/health
curl http://127.0.0.1:8756/status
```

## Configuration

Settings are loaded from `JARVIS_`-prefixed environment variables and
an optional `.env` file at the repository root. A missing `.env` is
fine — defaults apply. Copy `.env.example` to `.env` to override.

| Variable | Default | Purpose |
|----------|---------|---------|
| `JARVIS_APP_ENV` | `development` | Environment name |
| `JARVIS_DEBUG` | `false` | Developer / verbose flag |
| `JARVIS_LOG_LEVEL` | `INFO` | Console log level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) |
| `JARVIS_LOG_DIR` | `<repo>/logs` | Rotating log directory |
| `JARVIS_HOST` | `127.0.0.1` | HTTP bind address (loopback by default) |
| `JARVIS_PORT` | `8756` | HTTP bind port (`1024`–`65535`) |

Invalid `JARVIS_LOG_LEVEL` values raise a validation error at load time.
`JARVIS_PORT` outside `1024`–`65535` is also rejected. Binding
`JARVIS_HOST` to a non-loopback address logs a warning: there is no
authentication layer yet.

## Test

From the repository root, with the virtual environment active:

```bash
pytest
```

All tests should pass.

## Verification

A new contributor can confirm the foundation is healthy with:

1. Create and activate a virtual environment (see [Setup](#setup)).
2. Install dependencies: `pip install -e ".[dev]"`.
3. Run `python -m jarvis.main` — confirm the startup message appears on
   the console **and** in `logs/jarvis.log`, then confirm exit code `0`.
4. Run `python -m jarvis.server` and `curl http://127.0.0.1:8756/health`
   — confirm `{"status":"ok"}`.
5. Run `pytest` from the repository root — all tests pass.
6. Confirm `git status` does not list `.env`, `__pycache__/`, virtual
   environment directories, or `logs/*.log` as untracked files that
   would be committed (they are ignored).

## Project layout

```text
.
├── src/jarvis/          # installable package
│   ├── main.py          # Phase 1 smoke-test entry
│   ├── server.py        # Phase 3 HTTP entry (uvicorn)
│   ├── logging_setup.py # console + rotating file logging
│   ├── core/            # FastAPI app factory + middleware
│   ├── tools/           # placeholder (Phase 5)
│   └── config/          # settings + repo-root paths
├── tests/               # pytest suite
├── logs/                # rotating log files (gitignored)
├── docs/ARCHITECTURE.md
├── pyproject.toml
└── .env.example         # no real values
```

## Logging

`jarvis.logging_setup.configure_logging()` installs:

- a console handler (level from `JARVIS_LOG_LEVEL`, default INFO)
- a rotating file handler under `logs/jarvis.log` (DEBUG and above,
  1 MiB per file, 5 backups)

Do not log credentials, tokens, file contents, or a full `Settings` dump.

## Scope

Phase 3 adds the local HTTP service only. Permissions, tools, and LLM
integration belong to later phases.
