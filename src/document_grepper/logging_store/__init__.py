"""Application log, search history, and process records. Does not log file body text."""

from __future__ import annotations

import json
import logging
import sqlite3
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler

from document_grepper.paths import ensure_data_dirs, history_path, log_path

_LOGGER: logging.Logger | None = None

HISTORY_SQL = """
CREATE TABLE IF NOT EXISTS search_history (
  history_id INTEGER PRIMARY KEY,
  searched_at TEXT NOT NULL,
  query TEXT NOT NULL,
  index_ids TEXT NOT NULL,
  hit_count INTEGER NOT NULL,
  status TEXT NOT NULL
);
"""


def now_iso() -> str:
    return datetime.now().isoformat(timespec="microseconds")


def get_logger() -> logging.Logger:
    global _LOGGER
    if _LOGGER is not None:
        return _LOGGER
    ensure_data_dirs()
    logger = logging.getLogger("document_grepper")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    handler = RotatingFileHandler(
        log_path(),
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logger.propagate = False
    _LOGGER = logger
    return logger


def log_event(message: str, **fields: object) -> None:
    parts = [message]
    for key, value in fields.items():
        parts.append(f"{key}={value}")
    get_logger().info(" ".join(parts))


def _connect_history() -> sqlite3.Connection:
    ensure_data_dirs()
    conn = sqlite3.connect(history_path())
    conn.execute(HISTORY_SQL)
    conn.commit()
    return conn


def record_search(query: str, index_ids: list[str], hit_count: int, status: str) -> None:
    conn = _connect_history()
    try:
        conn.execute(
            "INSERT INTO search_history (searched_at, query, index_ids, hit_count, status) VALUES (?, ?, ?, ?, ?)",
            (now_iso(), query, json.dumps(index_ids, ensure_ascii=False), hit_count, status),
        )
        conn.execute(
            """
            DELETE FROM search_history
            WHERE history_id NOT IN (
              SELECT history_id FROM search_history ORDER BY history_id DESC LIMIT 1000
            )
            """
        )
        conn.commit()
    finally:
        conn.close()
    log_event("search", hit_count=hit_count, status=status, index_count=len(index_ids))


def list_search_history(limit: int = 1000) -> list[dict[str, object]]:
    conn = _connect_history()
    try:
        rows = conn.execute(
            "SELECT searched_at, query, index_ids, hit_count, status FROM search_history ORDER BY history_id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    finally:
        conn.close()
    result = []
    for searched_at, query, index_ids, hit_count, status in rows:
        result.append(
            {
                "searched_at": searched_at,
                "query": query,
                "index_ids": json.loads(index_ids),
                "hit_count": hit_count,
                "status": status,
            }
        )
    return result


def reset_logger() -> None:
    global _LOGGER
    if _LOGGER is not None:
        for handler in list(_LOGGER.handlers):
            handler.close()
            _LOGGER.removeHandler(handler)
    _LOGGER = None
