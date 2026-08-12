"""Repository path resolution for JARVIS.

This module is the single source of truth for locating the repository
root. Other packages must not walk ``Path(__file__)`` themselves.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def get_repo_root() -> Path:
    """Return the repository root directory.

    Walks upward from this file until a directory containing
    ``pyproject.toml`` is found. The result is cached.

    Returns:
        Absolute path to the repository root.

    Raises:
        FileNotFoundError: If no ancestor directory contains
            ``pyproject.toml`` (for example when the package is
            installed from a wheel rather than an editable checkout).
    """
    start = Path(__file__).resolve().parent
    for candidate in (start, *start.parents):
        if (candidate / "pyproject.toml").is_file():
            return candidate
    raise FileNotFoundError(
        "Could not locate the JARVIS repository root: no pyproject.toml "
        f"found walking up from {start}."
    )
