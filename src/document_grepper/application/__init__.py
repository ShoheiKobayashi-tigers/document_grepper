"""Use-case orchestration for the GUI. Does not import parse libraries."""

from __future__ import annotations

from pathlib import Path
from threading import Event

from document_grepper.config import (
    exclusions_from_settings,
    format_exclusion_lines,
    load_settings,
    parse_exclusion_lines,
    parse_extension_lines,
    save_settings,
)
from document_grepper.csv_export import CsvOptions, write_csv
from document_grepper.errors import AppError, Exclusion, OperationResult, STATUS_FAILED, STATUS_SUCCESS
from document_grepper.index import (
    cleanup_startup,
    create_index,
    delete_index,
    diff_update,
    list_indexes,
    load_index_info,
    rebuild,
    save_individual_exclusions,
)
from document_grepper.logging_store import log_event
from document_grepper.paths import ensure_data_dirs
from document_grepper.search import SearchRequest, SearchResult, search, split_keywords

MSG = {
    "MSG-001": "Excel の検索単位はセルです。セルをまたぐ一致は対象外です。",
    "MSG-002": "ファイル名の一致は、内容の一致とは別の結果として表示します。",
    "MSG-003": "正規表現が不正です。検索は実行していません。",
    "MSG-004": "正規表現検索が時間制限を超えました。正常完了ではありません。",
    "MSG-005": "処理を中断しました。正常完了ではありません。",
    "MSG-006": "更新に失敗しました。直前の正常な索引を残しています。",
    "MSG-007": "解析できなかったファイルがあります。未検索として件数を表示します。",
    "MSG-008": "ネットワーク共有は初期リリースの対象外です。検索しません。",
    "MSG-009": "このインデックスを削除します。元ファイルは削除しません。",
    "MSG-010": "全件再構築を実行します。",
    "MSG-011": "除外条件を保存しました。索引へ反映するには、差分更新または全件再構築を実行してください。",
}


def startup() -> None:
    ensure_data_dirs()
    cleanup_startup()
    load_settings()
    log_event("startup")


def run_create(name: str, folders: list[str], exclusion_text: str, cancel: Event | None = None, progress=None) -> OperationResult:
    exclusions = parse_exclusion_lines(exclusion_text)
    return create_index(name, folders, exclusions, cancel=cancel, progress=progress)


def run_diff(index_id: str, cancel: Event | None = None, progress=None) -> OperationResult:
    return diff_update(index_id, cancel=cancel, progress=progress)


def run_rebuild(index_id: str, cancel: Event | None = None, progress=None) -> OperationResult:
    return rebuild(index_id, cancel=cancel, progress=progress)


def run_delete(index_id: str) -> OperationResult:
    return delete_index(index_id)


def run_search(
    index_ids: list[str],
    keywords_text: str,
    regex: bool,
    case_sensitive: bool,
    cancel: Event | None = None,
) -> SearchResult:
    if not index_ids:
        return SearchResult(status=STATUS_FAILED, message="インデックスを選択してください。", csv_allowed=False)
    if not split_keywords(keywords_text):
        return SearchResult(status=STATUS_FAILED, message="キーワードを入力してください。", csv_allowed=False)
    settings = load_settings()
    settings["last_index_ids"] = list(index_ids)
    try:
        save_settings(settings)
    except AppError:
        pass
    return search(
        SearchRequest(
            index_ids=index_ids,
            keywords_text=keywords_text,
            regex=regex,
            case_sensitive=case_sensitive,
        ),
        cancel=cancel,
    )


def run_csv(result: SearchResult, options: CsvOptions, dest: str | Path) -> OperationResult:
    try:
        write_csv(result, options, dest)
        return OperationResult(True, STATUS_SUCCESS, f"保存しました: {dest}")
    except AppError as exc:
        return OperationResult(False, STATUS_FAILED, "保存に失敗しました。", exc.code)


def run_save_settings(common_exclusion_text: str, extension_text: str) -> OperationResult:
    try:
        exclusions = parse_exclusion_lines(common_exclusion_text)
        extensions = parse_extension_lines(extension_text)
        settings = load_settings()
        settings["common_exclusions"] = [
            {"match_kind": item.match_kind, "pattern": item.pattern} for item in exclusions
        ]
        settings["text_extensions"] = extensions
        save_settings(settings)
        return OperationResult(True, STATUS_SUCCESS, MSG["MSG-011"])
    except AppError as exc:
        return OperationResult(False, STATUS_FAILED, exc.message, exc.code)


def run_save_individual_exclusions(index_id: str, exclusion_text: str) -> OperationResult:
    exclusions = parse_exclusion_lines(exclusion_text)
    result = save_individual_exclusions(index_id, exclusions)
    if result.ok:
        result.message = MSG["MSG-011"]
    return result


def current_settings_view() -> dict:
    settings = load_settings()
    exclusions = exclusions_from_settings(settings)
    return {
        "common_exclusions": format_exclusion_lines(exclusions),
        "text_extensions": "\n".join(settings.get("text_extensions") or []),
        "last_index_ids": list(settings.get("last_index_ids") or []),
    }


def indexes() -> list:
    return list_indexes()


def index_info(index_id: str):
    return load_index_info(index_id)


def exclusion_text_for(index_id: str) -> str:
    info = load_index_info(index_id)
    if info is None:
        return ""
    return format_exclusion_lines(info.exclusions)
