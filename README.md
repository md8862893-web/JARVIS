# JARVIS

Desktop assistant for Windows 10/11. This repository is in **Phase 1 —
project foundation**: a runnable Python skeleton with logging and tests.
There are no tools, no LLM calls, and no system-control code yet.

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
(`pytest` is the only extra package in this phase):

```bash
pip install -e ".[dev]"
```

## Run

```bash
python -m jarvis.main
```

This configures logging, writes `JARVIS foundation initialized` to both
the console and `logs/jarvis.log`, and exits with status code `0`.

Confirm the exit code:

```bash
# Linux / macOS
echo $?

# Windows (cmd)
echo %ERRORLEVEL%
```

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
4. Run `pytest` from the repository root — all tests pass.
5. Confirm `git status` does not list `.env`, `__pycache__/`, virtual
   environment directories, or `logs/*.log` as untracked files that
   would be committed (they are ignored).

## Project layout

```text
.
├── src/jarvis/          # installable package
│   ├── main.py          # entry point
│   ├── logging_setup.py # console + rotating file logging
│   ├── core/            # placeholder (Phase 3)
│   ├── tools/           # placeholder (Phase 5)
│   └── config/          # placeholder (Phase 2)
├── tests/               # pytest suite
├── logs/                # rotating log files (gitignored)
├── docs/ARCHITECTURE.md
├── pyproject.toml
└── .env.example         # no real values
```

## Logging

`jarvis.logging_setup.configure_logging()` installs:

- a console handler (INFO and above)
- a rotating file handler under `logs/jarvis.log` (DEBUG and above,
  1 MiB per file, 5 backups)

Do not log credentials, tokens, or file contents.

## Scope

Phase 1 is scaffolding only. Configuration, the FastAPI service layer,
permissions, tools, and LLM integration belong to later phases.
