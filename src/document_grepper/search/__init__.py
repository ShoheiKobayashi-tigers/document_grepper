"""Normal search, regex search, filename search, and cross-index search."""

from __future__ import annotations

import multiprocessing
import re
import sqlite3
import time
from dataclasses import asdict, dataclass, field
from threading import Event

from document_grepper.errors import (
    E_SEARCH_001,
    E_SEARCH_002,
    E_SEARCH_003,
    E_SEARCH_004,
    STATUS_INTERRUPT,
    STATUS_INVALID_REGEX,
    STATUS_PARTIAL,
    STATUS_SUCCESS,
    STATUS_TIMEOUT,
)
from document_grepper.index.store import connect, load_index_info
from document_grepper.logging_store import record_search
from document_grepper.paths import current_db

REGEX_TIMEOUT_SEC = 60.0


@dataclass
class SearchHit:
    index_id: str
    index_name: str
    full_path: str
    keyword: str
    matched_text: str
    hit_kind: str
    position: str
    sheet_name: str | None = None
    cell_address: str | None = None
    line_no: int | None = None
    paragraph_label: str | None = None
    regex_pattern: str = ""


@dataclass
class SearchRequest:
    index_ids: list[str]
    keywords_text: str
    regex: bool = False
    case_sensitive: bool = False
    timeout_sec: float = REGEX_TIMEOUT_SEC


@dataclass
class SearchResult:
    status: str
    hits: list[SearchHit] = field(default_factory=list)
    unparsed_count: int = 0
    message: str = ""
    code: str | None = None
    csv_allowed: bool = False


def split_keywords(text: str) -> list[str]:
    keywords: list[str] = []
    for line in text.splitlines():
        if line.strip() == "":
            continue
        keywords.append(line)
    return keywords


def format_position(row: sqlite3.Row) -> str:
    kind = row["unit_kind"]
    if kind == "cell":
        sheet = row["sheet_name"] or ""
        addr = row["cell_address"] or ""
        return f"{sheet}!{addr}" if sheet or addr else ""
    if kind == "line":
        return str(row["line_no"] or "")
    story = row["story"] or "body"
    section = row["section_no"]
    table_no = row["table_no"]
    row_no = row["row_no"]
    col_no = row["col_no"]
    para = row["paragraph_no"]
    if kind == "paragraph":
        return str(para or "")
    if kind in {"header", "footer"} and not table_no:
        label = "ヘッダー" if kind == "header" or story == "header" else "フッター"
        return f"{label}{section} 段落{para}"
    if kind == "table_cell":
        table_part = f"表{table_no} 行{row_no} 列{col_no} 段落{para}"
        if story == "header":
            return f"ヘッダー{section} {table_part}"
        if story == "footer":
            return f"フッター{section} {table_part}"
        return table_part
    return ""


def paragraph_label(row: sqlite3.Row) -> str | None:
    kind = row["unit_kind"]
    if kind in {"cell", "line"}:
        return None
    return format_position(row)


def _contains(haystack: str, needle: str, case_sensitive: bool) -> str | None:
    if case_sensitive:
        pos = haystack.find(needle)
        if pos < 0:
            return None
        return haystack[pos : pos + len(needle)]
    lower_h = haystack.lower()
    lower_n = needle.lower()
    pos = lower_h.find(lower_n)
    if pos < 0:
        return None
    return haystack[pos : pos + len(needle)]


def _excel_normal_match(row: sqlite3.Row, keyword: str, case_sensitive: bool) -> str | None:
    cached = row["cached_value"]
    formula = row["formula_text"]
    if cached:
        hit = _contains(cached, keyword, case_sensitive)
        if hit is not None:
            return hit
    if formula:
        hit = _contains(formula, keyword, case_sensitive)
        if hit is not None:
            return hit
    return _contains(row["text"], keyword, case_sensitive)


def _compile_patterns(keywords: list[str], case_sensitive: bool) -> list[re.Pattern[str]] | None:
    flags = 0 if case_sensitive else re.IGNORECASE
    compiled: list[re.Pattern[str]] = []
    try:
        for keyword in keywords:
            compiled.append(re.compile(keyword, flags))
    except re.error:
        return None
    return compiled


def _search_one_index(
    index_id: str,
    keywords: list[str],
    *,
    regex: bool,
    case_sensitive: bool,
    patterns: list[re.Pattern[str]] | None,
    cancel: Event | None,
    deadline: float | None,
) -> tuple[list[SearchHit], int, str | None]:
    info = load_index_info(index_id)
    db = current_db(index_id)
    if info is None or not db.exists():
        raise FileNotFoundError(index_id)
    conn = connect(db, readonly=True)
    hits: list[SearchHit] = []
    try:
        unparsed = conn.execute("SELECT COUNT(*) FROM parse_failure").fetchone()[0]
        units = conn.execute(
            """
            SELECT u.*, f.full_path
            FROM search_unit u
            JOIN indexed_file f ON f.file_id = u.file_id
            """
        )
        for row in units:
            if cancel is not None and cancel.is_set():
                return hits, unparsed, STATUS_INTERRUPT
            if deadline is not None and time.monotonic() > deadline:
                return hits, unparsed, STATUS_TIMEOUT
            text = row["text"]
            for idx, keyword in enumerate(keywords):
                if regex:
                    pattern = patterns[idx]
                    matched = pattern.search(text)
                    if matched:
                        hits.append(
                            SearchHit(
                                index_id=index_id,
                                index_name=info.name,
                                full_path=row["full_path"],
                                keyword=keyword,
                                matched_text=matched.group(0),
                                hit_kind="内容",
                                position=format_position(row),
                                sheet_name=row["sheet_name"],
                                cell_address=row["cell_address"],
                                line_no=row["line_no"],
                                paragraph_label=paragraph_label(row),
                                regex_pattern=keyword,
                            )
                        )
                else:
                    if row["unit_kind"] == "cell":
                        matched_text = _excel_normal_match(row, keyword, case_sensitive)
                    else:
                        matched_text = _contains(text, keyword, case_sensitive)
                    if matched_text is not None:
                        hits.append(
                            SearchHit(
                                index_id=index_id,
                                index_name=info.name,
                                full_path=row["full_path"],
                                keyword=keyword,
                                matched_text=matched_text,
                                hit_kind="内容",
                                position=format_position(row),
                                sheet_name=row["sheet_name"],
                                cell_address=row["cell_address"],
                                line_no=row["line_no"],
                                paragraph_label=paragraph_label(row),
                            )
                        )
        if not regex:
            files = conn.execute("SELECT full_path FROM indexed_file")
            for file_row in files:
                if cancel is not None and cancel.is_set():
                    return hits, unparsed, STATUS_INTERRUPT
                full_path = file_row["full_path"]
                for keyword in keywords:
                    matched_text = _contains(full_path, keyword, case_sensitive)
                    if matched_text is not None:
                        hits.append(
                            SearchHit(
                                index_id=index_id,
                                index_name=info.name,
                                full_path=full_path,
                                keyword=keyword,
                                matched_text=matched_text,
                                hit_kind="ファイル名",
                                position="",
                            )
                        )
        return hits, unparsed, None
    finally:
        conn.close()


def _hit_from_dict(data: dict) -> SearchHit:
    return SearchHit(**data)


def _regex_worker(data_root: str, payload: dict, queue) -> None:
    from document_grepper.paths import set_data_dir

    set_data_dir(data_root)
    request = SearchRequest(**payload)
    keywords = split_keywords(request.keywords_text)
    patterns = _compile_patterns(keywords, request.case_sensitive)
    deadline = time.monotonic() + request.timeout_sec
    all_hits: list[SearchHit] = []
    unparsed = 0
    failed_indexes = 0
    status_override = None
    for index_id in request.index_ids:
        try:
            hits, count, stop = _search_one_index(
                index_id,
                keywords,
                regex=True,
                case_sensitive=request.case_sensitive,
                patterns=patterns,
                cancel=None,
                deadline=deadline,
            )
            all_hits.extend(hits)
            unparsed += count
            if stop:
                status_override = stop
                break
        except Exception:
            failed_indexes += 1
    queue.put(
        {
            "hits": [asdict(hit) for hit in all_hits],
            "unparsed": unparsed,
            "failed_indexes": failed_indexes,
            "status_override": status_override,
        }
    )


def _search_regex(request: SearchRequest, cancel: Event | None) -> SearchResult:
    from document_grepper.paths import data_dir

    keywords = split_keywords(request.keywords_text)
    patterns = _compile_patterns(keywords, request.case_sensitive)
    if patterns is None:
        result = SearchResult(
            STATUS_INVALID_REGEX,
            message="正規表現が不正です。検索は実行していません。",
            code=E_SEARCH_001,
            csv_allowed=False,
        )
        record_search(request.keywords_text, request.index_ids, 0, result.status)
        return result
    ctx = multiprocessing.get_context("spawn")
    queue = ctx.Queue()
    proc = ctx.Process(
        target=_regex_worker,
        args=(str(data_dir()), {
            "index_ids": list(request.index_ids),
            "keywords_text": request.keywords_text,
            "regex": True,
            "case_sensitive": request.case_sensitive,
            "timeout_sec": request.timeout_sec,
        }, queue),
    )
    proc.start()
    deadline = time.monotonic() + request.timeout_sec
    timed_out = False
    interrupted = False
    while proc.is_alive():
        if cancel is not None and cancel.is_set():
            interrupted = True
            proc.terminate()
            break
        if time.monotonic() > deadline:
            timed_out = True
            proc.terminate()
            break
        proc.join(0.05)
    proc.join(1)
    if interrupted:
        result = SearchResult(
            STATUS_INTERRUPT,
            message="処理を中断しました。正常完了ではありません。",
            code=E_SEARCH_004,
            csv_allowed=False,
        )
        record_search(request.keywords_text, request.index_ids, 0, result.status)
        return result
    if timed_out:
        result = SearchResult(
            STATUS_TIMEOUT,
            message="正規表現検索が時間制限を超えました。正常完了ではありません。",
            code=E_SEARCH_002,
            csv_allowed=False,
        )
        record_search(request.keywords_text, request.index_ids, 0, result.status)
        return result
    if queue.empty():
        result = SearchResult(
            STATUS_PARTIAL,
            message="検索の一部が失敗しました。正常完了ではありません。",
            code=E_SEARCH_003,
            csv_allowed=False,
        )
        record_search(request.keywords_text, request.index_ids, 0, result.status)
        return result
    payload = queue.get(timeout=1)
    hits = [_hit_from_dict(item) for item in payload["hits"]]
    unparsed = payload["unparsed"]
    if payload["status_override"] == STATUS_TIMEOUT:
        result = SearchResult(
            STATUS_TIMEOUT,
            hits=hits,
            unparsed_count=unparsed,
            message="正規表現検索が時間制限を超えました。正常完了ではありません。",
            code=E_SEARCH_002,
            csv_allowed=False,
        )
    elif payload["failed_indexes"]:
        result = SearchResult(
            STATUS_PARTIAL,
            hits=hits,
            unparsed_count=unparsed,
            message="検索の一部が失敗しました。正常完了ではありません。",
            code=E_SEARCH_003,
            csv_allowed=False,
        )
    else:
        result = SearchResult(
            STATUS_SUCCESS,
            hits=hits,
            unparsed_count=unparsed,
            message=f"{len(hits)} 件",
            csv_allowed=True,
        )
    record_search(request.keywords_text, request.index_ids, len(result.hits), result.status)
    return result


def search(request: SearchRequest, cancel: Event | None = None) -> SearchResult:
    keywords = split_keywords(request.keywords_text)
    if not request.index_ids or not keywords:
        result = SearchResult(STATUS_SUCCESS, csv_allowed=False, message="検索条件が不足しています。")
        return result
    if request.regex:
        return _search_regex(request, cancel)
    patterns = None
    deadline = None
    all_hits: list[SearchHit] = []
    unparsed = 0
    failed_indexes = 0
    opened = 0
    status_override = None
    for index_id in request.index_ids:
        if cancel is not None and cancel.is_set():
            status_override = STATUS_INTERRUPT
            break
        try:
            hits, count, stop = _search_one_index(
                index_id,
                keywords,
                regex=request.regex,
                case_sensitive=request.case_sensitive,
                patterns=patterns,
                cancel=cancel,
                deadline=deadline,
            )
            opened += 1
            all_hits.extend(hits)
            unparsed += count
            if stop:
                status_override = stop
                break
        except Exception:
            failed_indexes += 1
    if status_override == STATUS_INTERRUPT:
        result = SearchResult(
            STATUS_INTERRUPT,
            hits=all_hits,
            unparsed_count=unparsed,
            message="処理を中断しました。正常完了ではありません。",
            code=E_SEARCH_004,
            csv_allowed=False,
        )
    elif status_override == STATUS_TIMEOUT:
        result = SearchResult(
            STATUS_TIMEOUT,
            hits=all_hits,
            unparsed_count=unparsed,
            message="正規表現検索が時間制限を超えました。正常完了ではありません。",
            code=E_SEARCH_002,
            csv_allowed=False,
        )
    elif failed_indexes:
        result = SearchResult(
            STATUS_PARTIAL,
            hits=all_hits,
            unparsed_count=unparsed,
            message="検索の一部が失敗しました。正常完了ではありません。",
            code=E_SEARCH_003,
            csv_allowed=False,
        )
    else:
        message = f"{len(all_hits)} 件"
        result = SearchResult(
            STATUS_SUCCESS,
            hits=all_hits,
            unparsed_count=unparsed,
            message=message,
            csv_allowed=True,
        )
    record_search(request.keywords_text, request.index_ids, len(result.hits), result.status)
    return result
