"""Local data directories. Default root is %LOCALAPPDATA%\\document_grepper."""

from __future__ import annotations

import os
from pathlib import Path

_override: Path | None = None


def set_data_dir(path: str | Path | None) -> None:
    """Override the data root. Tests use this. Product default stays LOCALAPPDATA."""
    global _override
    _override = Path(path) if path is not None else None


def data_dir() -> Path:
    if _override is not None:
        return _override
    local = os.environ.get("LOCALAPPDATA")
    if not local:
        local = str(Path.home() / "AppData" / "Local")
    return Path(local) / "document_grepper"


def settings_path() -> Path:
    return data_dir() / "settings.json"


def history_path() -> Path:
    return data_dir() / "history.sqlite"


def log_path() -> Path:
    return data_dir() / "logs" / "app.log"


def tmp_dir() -> Path:
    return data_dir() / "tmp"


def indexes_dir() -> Path:
    return data_dir() / "indexes"


def index_dir(index_id: str) -> Path:
    return indexes_dir() / index_id


def current_db(index_id: str) -> Path:
    return index_dir(index_id) / "current.sqlite"


def work_db(index_id: str) -> Path:
    return index_dir(index_id) / "work.sqlite"


def ensure_data_dirs() -> None:
    data_dir().mkdir(parents=True, exist_ok=True)
    tmp_dir().mkdir(parents=True, exist_ok=True)
    (data_dir() / "logs").mkdir(parents=True, exist_ok=True)
    indexes_dir().mkdir(parents=True, exist_ok=True)
