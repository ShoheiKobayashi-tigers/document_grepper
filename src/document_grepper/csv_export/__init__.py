"""Write the four CSV formats from a successful search result."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from document_grepper.errors import E_CSV_001, STATUS_SUCCESS, AppError
from document_grepper.search import SearchHit, SearchResult

FORMAT_KEYWORD = "keyword"
FORMAT_FILE = "file"
FORMAT_KEYWORD_AGG = "keyword_agg"
FORMAT_HIT = "hit"

COLUMNS = {
    FORMAT_KEYWORD: ["インデックス名", "検索キーワード", "ファイル名", "フルパス", "ヒット件数"],
    FORMAT_FILE: ["インデックス名", "ファイル名", "フルパス", "ヒット件数", "一致した検索キーワード"],
    FORMAT_KEYWORD_AGG: ["検索キーワード", "ヒット件数", "ヒットファイル数"],
    FORMAT_HIT: [
        "インデックス名",
        "ファイル名",
        "フルパス",
        "検索キーワード",
        "正規表現パターン",
        "実一致文字列",
        "シート名",
        "セル番地",
        "行番号",
        "段落番号",
        "ヒット種別",
    ],
}


@dataclass
class CsvOptions:
    format_id: str = FORMAT_HIT
    columns: list[str] | None = None
    aggregate: bool = False
    sort: str = "path"
    header: bool = True


def _filename(full_path: str) -> str:
    return Path(full_path).name


def _position_key(hit: SearchHit) -> str:
    if hit.hit_kind == "ファイル名":
        return "ファイル"
    return hit.position


def _dedupe(hits: list[SearchHit], aggregate: bool) -> list[SearchHit]:
    if not aggregate:
        return list(hits)
    seen: set[tuple] = set()
    result: list[SearchHit] = []
    for hit in hits:
        key = (hit.index_name, hit.full_path, _position_key(hit), hit.keyword)
        if key in seen:
            continue
        seen.add(key)
        result.append(hit)
    return result


def _hit_rows(hits: list[SearchHit]) -> list[dict[str, str]]:
    rows = []
    for hit in hits:
        rows.append(
            {
                "インデックス名": hit.index_name,
                "ファイル名": _filename(hit.full_path),
                "フルパス": hit.full_path,
                "検索キーワード": hit.keyword,
                "正規表現パターン": hit.regex_pattern,
                "実一致文字列": hit.matched_text,
                "シート名": hit.sheet_name or "",
                "セル番地": hit.cell_address or "",
                "行番号": "" if hit.line_no is None else str(hit.line_no),
                "段落番号": hit.paragraph_label or "",
                "ヒット種別": hit.hit_kind,
                "_position": _position_key(hit),
                "_count": "1",
            }
        )
        if hit.hit_kind == "ファイル名":
            rows[-1]["シート名"] = ""
            rows[-1]["セル番地"] = ""
            rows[-1]["行番号"] = ""
            rows[-1]["段落番号"] = ""
    return rows


def _keyword_rows(hits: list[SearchHit]) -> list[dict[str, str]]:
    grouped: dict[tuple[str, str, str], dict[str, str]] = {}
    for hit in hits:
        key = (hit.index_name, hit.keyword, hit.full_path)
        if key not in grouped:
            grouped[key] = {
                "インデックス名": hit.index_name,
                "検索キーワード": hit.keyword,
                "ファイル名": _filename(hit.full_path),
                "フルパス": hit.full_path,
                "ヒット件数": "0",
                "_position": "",
            }
        grouped[key]["ヒット件数"] = str(int(grouped[key]["ヒット件数"]) + 1)
    return list(grouped.values())


def _file_rows(hits: list[SearchHit]) -> list[dict[str, str]]:
    grouped: dict[tuple[str, str], dict[str, object]] = {}
    for hit in hits:
        key = (hit.index_name, hit.full_path)
        if key not in grouped:
            grouped[key] = {
                "インデックス名": hit.index_name,
                "ファイル名": _filename(hit.full_path),
                "フルパス": hit.full_path,
                "ヒット件数": 0,
                "keywords": [],
                "_position": "",
                "検索キーワード": "",
            }
        grouped[key]["ヒット件数"] = int(grouped[key]["ヒット件数"]) + 1
        keywords: list[str] = grouped[key]["keywords"]  # type: ignore[assignment]
        if hit.keyword not in keywords:
            keywords.append(hit.keyword)
    rows = []
    for item in grouped.values():
        keywords = item["keywords"]
        rows.append(
            {
                "インデックス名": str(item["インデックス名"]),
                "ファイル名": str(item["ファイル名"]),
                "フルパス": str(item["フルパス"]),
                "ヒット件数": str(item["ヒット件数"]),
                "一致した検索キーワード": "; ".join(keywords),  # type: ignore[arg-type]
                "検索キーワード": keywords[0] if keywords else "",  # type: ignore[index]
                "_position": "",
            }
        )
    return rows


def _agg_rows(hits: list[SearchHit]) -> list[dict[str, str]]:
    grouped: dict[str, dict[str, object]] = {}
    for hit in hits:
        if hit.keyword not in grouped:
            grouped[hit.keyword] = {"count": 0, "files": set()}
        grouped[hit.keyword]["count"] = int(grouped[hit.keyword]["count"]) + 1
        files: set[tuple[str, str]] = grouped[hit.keyword]["files"]  # type: ignore[assignment]
        files.add((hit.index_name, hit.full_path))
    rows = []
    for keyword, item in grouped.items():
        files = item["files"]
        rows.append(
            {
                "検索キーワード": keyword,
                "ヒット件数": str(item["count"]),
                "ヒットファイル数": str(len(files)),  # type: ignore[arg-type]
                "フルパス": "",
                "インデックス名": "",
                "_position": "",
            }
        )
    return rows


def _sort_rows(rows: list[dict[str, str]], sort: str, format_id: str) -> list[dict[str, str]]:
    def key_path(row: dict[str, str]):
        return (
            row.get("フルパス", ""),
            row.get("インデックス名", ""),
            row.get("フルパス", ""),
            row.get("検索キーワード", ""),
            row.get("_position", ""),
        )

    def key_keyword(row: dict[str, str]):
        return (
            row.get("検索キーワード", ""),
            row.get("インデックス名", ""),
            row.get("フルパス", ""),
            row.get("検索キーワード", ""),
            row.get("_position", ""),
        )

    def key_count(row: dict[str, str]):
        count = int(row.get("ヒット件数") or 0)
        return (
            -count,
            row.get("インデックス名", ""),
            row.get("フルパス", ""),
            row.get("検索キーワード", ""),
            row.get("_position", ""),
        )

    if sort == "keyword":
        return sorted(rows, key=key_keyword)
    if sort == "count" and format_id != FORMAT_HIT:
        return sorted(rows, key=key_count)
    return sorted(rows, key=key_path)


def build_rows(result: SearchResult, options: CsvOptions) -> tuple[list[str], list[dict[str, str]]]:
    hits = _dedupe(result.hits, options.aggregate)
    if options.format_id == FORMAT_KEYWORD:
        rows = _keyword_rows(hits)
    elif options.format_id == FORMAT_FILE:
        rows = _file_rows(hits)
    elif options.format_id == FORMAT_KEYWORD_AGG:
        rows = _agg_rows(hits)
    else:
        rows = _hit_rows(hits)
    rows = _sort_rows(rows, options.sort, options.format_id)
    columns = options.columns or list(COLUMNS[options.format_id])
    return columns, rows


def write_csv(result: SearchResult, options: CsvOptions, dest: str | Path) -> None:
    if result.status != STATUS_SUCCESS or not result.csv_allowed:
        raise AppError(E_CSV_001, "正常完了した検索結果だけを CSV に出せます。")
    columns, rows = build_rows(result, options)
    path = Path(dest)
    try:
        with path.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.writer(fh, delimiter=",", quoting=csv.QUOTE_MINIMAL)
            if options.header:
                writer.writerow(columns)
            if not rows:
                return
            for row in rows:
                writer.writerow([row.get(col, "") for col in columns])
    except OSError as exc:
        raise AppError(E_CSV_001, "CSV の保存に失敗しました。") from exc
