"""Create, diff, rebuild, delete, and protect indexes."""

from __future__ import annotations

import os
import shutil
import sqlite3
import uuid
from collections.abc import Callable
from pathlib import Path
from threading import Event

from document_grepper.config import exclusions_from_settings, load_settings, target_extensions
from document_grepper.errors import (
    E_IDX_001,
    E_IDX_002,
    E_IDX_003,
    E_IDX_004,
    E_SKIP_001,
    E_SKIP_002,
    PARSE_REASON,
    SKIP_REASON,
    AppError,
    Exclusion,
    IndexInfo,
    OperationResult,
    STATUS_FAILED,
    STATUS_INTERRUPT,
    STATUS_SUCCESS,
)
from document_grepper.index.exclude import is_excluded
from document_grepper.index.store import (
    cleanup_startup,
    connect,
    copy_current_to_work,
    delete_file_rows,
    discard_work,
    file_stamp,
    find_by_name,
    init_schema,
    insert_skipped,
    list_indexes,
    load_index_info,
    refresh_counts,
    switch_work_to_current,
)
from document_grepper.logging_store import log_event, now_iso
from document_grepper.parse import parse_file
from document_grepper.parse.network import is_network_share
from document_grepper.paths import current_db, ensure_data_dirs, index_dir, work_db

ProgressCb = Callable[[str, int, int], None]


def _cancelled(cancel: Event | None) -> bool:
    return bool(cancel is not None and cancel.is_set())


def _progress(cb: ProgressCb | None, message: str, current: int, total: int) -> None:
    if cb:
        cb(message, current, total)


def _walk_files(folders: list[str]) -> list[Path]:
    found: list[Path] = []
    seen: set[str] = set()
    for folder in folders:
        root = Path(folder)
        if not root.exists():
            continue
        if root.is_file():
            key = str(root.resolve()) if root.exists() else str(root)
            if key not in seen:
                seen.add(key)
                found.append(root)
            continue
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            dirnames[:] = [name for name in dirnames if not Path(dirpath, name).is_symlink()]
            for filename in filenames:
                path = Path(dirpath) / filename
                key = str(path)
                if key not in seen:
                    seen.add(key)
                    found.append(path)
    return found


def _common_exclusions() -> list[Exclusion]:
    return exclusions_from_settings(load_settings())


def _write_meta(
    conn: sqlite3.Connection,
    *,
    index_id: str,
    name: str,
    created_at: str,
    folders: list[str],
    exclusions: list[Exclusion],
    status: str,
) -> None:
    conn.execute("DELETE FROM index_meta")
    conn.execute("DELETE FROM index_folder")
    conn.execute("DELETE FROM exclusion")
    conn.execute(
        """
        INSERT INTO index_meta (
          index_id, name, created_at, updated_at, file_count, parse_failure_count, exclusion_count, status
        ) VALUES (?, ?, ?, ?, 0, 0, 0, ?)
        """,
        (index_id, name, created_at, created_at, status),
    )
    for folder in folders:
        conn.execute("INSERT INTO index_folder (folder_path) VALUES (?)", (folder,))
    for item in exclusions:
        conn.execute(
            "INSERT INTO exclusion (match_kind, pattern) VALUES (?, ?)",
            (item.match_kind, item.pattern),
        )


def _index_one_file(
    conn: sqlite3.Connection,
    path: Path,
    *,
    common: list[Exclusion],
    individual: list[Exclusion],
    text_exts: set[str],
) -> None:
    full_path = str(path)
    delete_file_rows(conn, full_path)
    if is_network_share(full_path):
        insert_skipped(conn, full_path, SKIP_REASON[E_SKIP_002])
        return
    if is_excluded(full_path, common, individual):
        insert_skipped(conn, full_path, SKIP_REASON[E_SKIP_001])
        return
    suffix = path.suffix.lower()
    if suffix not in text_exts:
        return
    try:
        size, mtime = file_stamp(path)
    except PermissionError:
        conn.execute(
            "INSERT OR REPLACE INTO parse_failure (full_path, reason, occurred_at) VALUES (?, ?, ?)",
            (full_path, PARSE_REASON["E-PARSE-003"], now_iso()),
        )
        return
    except OSError:
        conn.execute(
            "INSERT OR REPLACE INTO parse_failure (full_path, reason, occurred_at) VALUES (?, ?, ?)",
            (full_path, PARSE_REASON["E-PARSE-001"], now_iso()),
        )
        return
    outcome = parse_file(path, text_extensions=text_exts - {".xlsx", ".xlsm", ".xls", ".docx", ".doc"})
    if not outcome.ok:
        reason = outcome.failure_reason or PARSE_REASON.get(outcome.failure_code or "", "解析不能")
        conn.execute(
            "INSERT OR REPLACE INTO parse_failure (full_path, reason, occurred_at) VALUES (?, ?, ?)",
            (full_path, reason, now_iso()),
        )
        return
    cursor = conn.execute(
        "INSERT INTO indexed_file (full_path, size, mtime, parser_kind) VALUES (?, ?, ?, ?)",
        (full_path, size, mtime, outcome.parser_kind),
    )
    file_id = cursor.lastrowid
    for unit in outcome.units:
        conn.execute(
            """
            INSERT INTO search_unit (
              file_id, unit_kind, sheet_name, cell_address, paragraph_no, line_no, section_no,
              story, table_no, row_no, col_no, text, formula_text, cached_value, cache_missing
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                file_id,
                unit.unit_kind,
                unit.sheet_name,
                unit.cell_address,
                unit.paragraph_no,
                unit.line_no,
                unit.section_no,
                unit.story,
                unit.table_no,
                unit.row_no,
                unit.col_no,
                unit.text,
                unit.formula_text,
                unit.cached_value,
                1 if unit.cache_missing else 0,
            ),
        )
    for code in outcome.skipped_codes:
        insert_skipped(conn, full_path, SKIP_REASON.get(code, "初期対象外"))


def _scan_into(
    conn: sqlite3.Connection,
    folders: list[str],
    individual: list[Exclusion],
    cancel: Event | None,
    progress: ProgressCb | None,
    label: str,
) -> str | None:
    common = _common_exclusions()
    text_exts = target_extensions()
    files = _walk_files(folders)
    total = len(files)
    for index, path in enumerate(files, start=1):
        if _cancelled(cancel):
            return STATUS_INTERRUPT
        _progress(progress, label, index, total)
        _index_one_file(conn, path, common=common, individual=individual, text_exts=text_exts)
        if index % 50 == 0:
            conn.commit()
    conn.commit()
    return None


def create_index(
    name: str,
    folders: list[str],
    exclusions: list[Exclusion] | None = None,
    cancel: Event | None = None,
    progress: ProgressCb | None = None,
) -> OperationResult:
    ensure_data_dirs()
    cleanup_startup()
    name = name.strip()
    exclusions = exclusions or []
    if not name:
        return OperationResult(False, STATUS_FAILED, "インデックス名を入力してください。", E_IDX_001)
    if not folders:
        return OperationResult(False, STATUS_FAILED, "対象フォルダを1件以上指定してください。", E_IDX_001)
    if find_by_name(name) is not None:
        return OperationResult(False, STATUS_FAILED, "同じ名前のインデックスがあります。", E_IDX_004)
    index_id = str(uuid.uuid4())
    folder = index_dir(index_id)
    folder.mkdir(parents=True, exist_ok=True)
    work = work_db(index_id)
    created_at = now_iso()
    conn = connect(work)
    try:
        init_schema(conn)
        _write_meta(
            conn,
            index_id=index_id,
            name=name,
            created_at=created_at,
            folders=folders,
            exclusions=exclusions,
            status="作成中",
        )
        conn.commit()
        interrupted = _scan_into(conn, folders, exclusions, cancel, progress, "インデックス作成")
        if interrupted:
            conn.close()
            discard_work(index_id)
            log_event("create_interrupt", index_id=index_id)
            return OperationResult(False, STATUS_INTERRUPT, "処理を中断しました。正常完了ではありません。")
        refresh_counts(conn)
        conn.execute("UPDATE index_meta SET status=?", ("正常",))
        conn.commit()
    except Exception as exc:
        conn.close()
        discard_work(index_id)
        log_event("create_fail", code=E_IDX_001, error=type(exc).__name__)
        return OperationResult(False, STATUS_FAILED, "インデックスの作成に失敗しました。", E_IDX_001)
    conn.close()
    try:
        switch_work_to_current(index_id)
    except Exception:
        discard_work(index_id)
        log_event("create_switch_fail", code=E_IDX_001)
        return OperationResult(False, STATUS_FAILED, "インデックスの作成に失敗しました。", E_IDX_001)
    info = load_index_info(index_id)
    log_event("create_ok", index_id=index_id, files=info.file_count if info else 0)
    return OperationResult(True, STATUS_SUCCESS, "作成完了", payload=info)


def _prepare_update(index_id: str) -> tuple[IndexInfo, sqlite3.Connection]:
    info = load_index_info(index_id)
    if info is None:
        raise AppError(E_IDX_002, "インデックスがありません。")
    copy_current_to_work(index_id)
    conn = connect(work_db(index_id))
    conn.execute("UPDATE index_meta SET status=?", ("更新中",))
    conn.commit()
    return info, conn


def _finish_update(index_id: str, conn: sqlite3.Connection) -> IndexInfo | None:
    refresh_counts(conn)
    conn.execute("UPDATE index_meta SET status=?", ("正常",))
    conn.commit()
    conn.close()
    switch_work_to_current(index_id)
    return load_index_info(index_id)


def _fail_update(index_id: str, conn: sqlite3.Connection | None, interrupted: bool) -> OperationResult:
    if conn is not None:
        conn.close()
    discard_work(index_id)
    if interrupted:
        log_event("update_interrupt", index_id=index_id)
        return OperationResult(False, STATUS_INTERRUPT, "処理を中断しました。正常完了ではありません。")
    log_event("update_fail", index_id=index_id, code=E_IDX_002)
    return OperationResult(
        False,
        STATUS_FAILED,
        "更新に失敗しました。直前の正常な索引を残しています。",
        E_IDX_002,
    )


def diff_update(
    index_id: str,
    cancel: Event | None = None,
    progress: ProgressCb | None = None,
) -> OperationResult:
    conn = None
    try:
        info, conn = _prepare_update(index_id)
        common = _common_exclusions()
        individual = info.exclusions
        text_exts = target_extensions()
        files = _walk_files(info.folders)
        seen = {str(path) for path in files}
        existing_files = {
            row["full_path"]: row
            for row in conn.execute("SELECT full_path, size, mtime FROM indexed_file")
        }
        existing_fail = {row["full_path"] for row in conn.execute("SELECT full_path FROM parse_failure")}
        existing_skip = {row["full_path"] for row in conn.execute("SELECT full_path FROM skipped_item")}
        known = set(existing_files) | existing_fail | existing_skip
        total = len(files)
        for index, path in enumerate(files, start=1):
            if _cancelled(cancel):
                return _fail_update(index_id, conn, True)
            _progress(progress, "差分更新", index, total)
            full_path = str(path)
            excluded = is_excluded(full_path, common, individual) or is_network_share(full_path)
            suffix = path.suffix.lower()
            target = suffix in text_exts
            if excluded or not target:
                _index_one_file(conn, path, common=common, individual=individual, text_exts=text_exts)
                continue
            try:
                size, mtime = file_stamp(path)
            except OSError:
                _index_one_file(conn, path, common=common, individual=individual, text_exts=text_exts)
                continue
            previous = existing_files.get(full_path)
            unchanged = previous is not None and previous["size"] == size and previous["mtime"] == mtime
            was_skipped = full_path in existing_skip
            was_failed = full_path in existing_fail
            if unchanged and not was_skipped and not was_failed:
                # Exclusion was re-checked above. Unchanged indexed files stay.
                conn.execute("DELETE FROM skipped_item WHERE full_path=?", (full_path,))
                continue
            _index_one_file(conn, path, common=common, individual=individual, text_exts=text_exts)
        for old_path in known:
            if old_path not in seen:
                delete_file_rows(conn, old_path)
        conn.commit()
        info_after = _finish_update(index_id, conn)
        log_event("diff_ok", index_id=index_id)
        return OperationResult(True, STATUS_SUCCESS, "更新完了", payload=info_after)
    except Exception:
        return _fail_update(index_id, conn, False)


def rebuild(
    index_id: str,
    cancel: Event | None = None,
    progress: ProgressCb | None = None,
) -> OperationResult:
    conn = None
    try:
        info, conn = _prepare_update(index_id)
        conn.execute("DELETE FROM search_unit")
        conn.execute("DELETE FROM indexed_file")
        conn.execute("DELETE FROM parse_failure")
        conn.execute("DELETE FROM skipped_item")
        conn.commit()
        interrupted = _scan_into(conn, info.folders, info.exclusions, cancel, progress, "全件再構築")
        if interrupted:
            return _fail_update(index_id, conn, True)
        info_after = _finish_update(index_id, conn)
        log_event("rebuild_ok", index_id=index_id)
        return OperationResult(True, STATUS_SUCCESS, "再構築完了", payload=info_after)
    except Exception:
        return _fail_update(index_id, conn, False)


def delete_index(index_id: str) -> OperationResult:
    folder = index_dir(index_id)
    try:
        if folder.exists():
            shutil.rmtree(folder)
        log_event("delete_ok", index_id=index_id)
        return OperationResult(True, STATUS_SUCCESS, "削除完了")
    except Exception:
        log_event("delete_fail", index_id=index_id, code=E_IDX_003)
        return OperationResult(False, STATUS_FAILED, "削除に失敗しました。", E_IDX_003)


def save_individual_exclusions(index_id: str, exclusions: list[Exclusion]) -> OperationResult:
    db = current_db(index_id)
    if not db.exists():
        return OperationResult(False, STATUS_FAILED, "インデックスがありません。", E_IDX_002)
    conn = None
    try:
        copy_current_to_work(index_id)
        conn = connect(work_db(index_id))
        conn.execute("DELETE FROM exclusion")
        for item in exclusions:
            conn.execute(
                "INSERT INTO exclusion (match_kind, pattern) VALUES (?, ?)",
                (item.match_kind, item.pattern),
            )
        conn.commit()
        conn.close()
        conn = None
        switch_work_to_current(index_id)
        return OperationResult(True, STATUS_SUCCESS, "保存完了")
    except Exception:
        if conn is not None:
            conn.close()
        discard_work(index_id)
        return OperationResult(False, STATUS_FAILED, "保存に失敗しました。", E_IDX_002)


__all__ = [
    "create_index",
    "diff_update",
    "rebuild",
    "delete_index",
    "is_excluded",
    "is_network_share",
    "list_indexes",
    "load_index_info",
    "save_individual_exclusions",
    "cleanup_startup",
]
