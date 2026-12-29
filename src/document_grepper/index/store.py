"""Index catalog, SQLite helpers, and atomic switch."""

from __future__ import annotations

import os
import shutil
import sqlite3
from pathlib import Path

from document_grepper.errors import Exclusion, IndexInfo
from document_grepper.index.schema import SCHEMA_SQL
from document_grepper.logging_store import now_iso
from document_grepper.paths import current_db, ensure_data_dirs, index_dir, indexes_dir, work_db


def connect(path: Path, *, readonly: bool = False) -> sqlite3.Connection:
    if readonly:
        uri = path.resolve().as_uri() + "?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
    else:
        conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_SQL)
    conn.commit()


def cleanup_startup() -> None:
    ensure_data_dirs()
    root = indexes_dir()
    if not root.exists():
        return
    for folder in root.iterdir():
        if not folder.is_dir():
            continue
        leftover = folder / "work.sqlite"
        if leftover.exists():
            leftover.unlink()
        current = folder / "current.sqlite"
        if not current.exists():
            shutil.rmtree(folder, ignore_errors=True)


def list_indexes() -> list[IndexInfo]:
    ensure_data_dirs()
    result: list[IndexInfo] = []
    root = indexes_dir()
    if not root.exists():
        return result
    for folder in sorted(root.iterdir()):
        db = folder / "current.sqlite"
        if not db.exists():
            continue
        info = load_index_info(folder.name)
        if info is not None:
            result.append(info)
    return result


def find_by_name(name: str) -> IndexInfo | None:
    for info in list_indexes():
        if info.name == name:
            return info
    return None


def load_index_info(index_id: str) -> IndexInfo | None:
    db = current_db(index_id)
    if not db.exists():
        return None
    conn = connect(db, readonly=True)
    try:
        row = conn.execute("SELECT * FROM index_meta LIMIT 1").fetchone()
        if row is None:
            return None
        folders = [r["folder_path"] for r in conn.execute("SELECT folder_path FROM index_folder")]
        exclusions = [
            Exclusion(r["match_kind"], r["pattern"])
            for r in conn.execute("SELECT match_kind, pattern FROM exclusion ORDER BY exclusion_id")
        ]
        return IndexInfo(
            index_id=row["index_id"],
            name=row["name"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            file_count=row["file_count"],
            parse_failure_count=row["parse_failure_count"],
            exclusion_count=row["exclusion_count"],
            status=row["status"],
            folders=folders,
            exclusions=exclusions,
        )
    finally:
        conn.close()


def copy_current_to_work(index_id: str) -> None:
    src_path = current_db(index_id)
    dst_path = work_db(index_id)
    if dst_path.exists():
        dst_path.unlink()
    src = sqlite3.connect(src_path)
    dst = sqlite3.connect(dst_path)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()


def switch_work_to_current(index_id: str) -> None:
    work = work_db(index_id)
    current = current_db(index_id)
    if not work.exists():
        raise FileNotFoundError(str(work))
    os.replace(work, current)


def discard_work(index_id: str) -> None:
    work = work_db(index_id)
    if work.exists():
        work.unlink()
    folder = index_dir(index_id)
    current = current_db(index_id)
    if folder.exists() and not current.exists():
        shutil.rmtree(folder, ignore_errors=True)


def file_stamp(path: Path) -> tuple[int, str]:
    stat = path.stat()
    mtime = datetime_from_mtime(stat.st_mtime)
    return stat.st_size, mtime


def datetime_from_mtime(mtime: float) -> str:
    from datetime import datetime

    return datetime.fromtimestamp(mtime).isoformat(timespec="microseconds")


def refresh_counts(conn: sqlite3.Connection) -> None:
    file_count = conn.execute("SELECT COUNT(*) FROM indexed_file").fetchone()[0]
    fail_count = conn.execute("SELECT COUNT(*) FROM parse_failure").fetchone()[0]
    skip_count = conn.execute("SELECT COUNT(*) FROM skipped_item").fetchone()[0]
    conn.execute(
        "UPDATE index_meta SET file_count=?, parse_failure_count=?, exclusion_count=?, updated_at=?",
        (file_count, fail_count, skip_count, now_iso()),
    )


def insert_skipped(conn: sqlite3.Connection, full_path: str, reason: str) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO skipped_item (full_path, reason, occurred_at) VALUES (?, ?, ?)",
        (full_path, reason, now_iso()),
    )


def delete_file_rows(conn: sqlite3.Connection, full_path: str) -> None:
    row = conn.execute("SELECT file_id FROM indexed_file WHERE full_path=?", (full_path,)).fetchone()
    if row:
        conn.execute("DELETE FROM search_unit WHERE file_id=?", (row[0],))
        conn.execute("DELETE FROM indexed_file WHERE file_id=?", (row[0],))
    conn.execute("DELETE FROM parse_failure WHERE full_path=?", (full_path,))
    conn.execute("DELETE FROM skipped_item WHERE full_path=?", (full_path,))
