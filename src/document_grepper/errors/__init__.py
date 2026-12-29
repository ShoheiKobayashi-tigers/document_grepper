"""Error codes and shared result types. No other package dependencies."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


E_PARSE_001 = "E-PARSE-001"
E_PARSE_002 = "E-PARSE-002"
E_PARSE_003 = "E-PARSE-003"
E_PARSE_004 = "E-PARSE-004"
E_SKIP_001 = "E-SKIP-001"
E_SKIP_002 = "E-SKIP-002"
E_SKIP_003 = "E-SKIP-003"
E_IDX_001 = "E-IDX-001"
E_IDX_002 = "E-IDX-002"
E_IDX_003 = "E-IDX-003"
E_IDX_004 = "E-IDX-004"
E_SEARCH_001 = "E-SEARCH-001"
E_SEARCH_002 = "E-SEARCH-002"
E_SEARCH_003 = "E-SEARCH-003"
E_SEARCH_004 = "E-SEARCH-004"
E_CSV_001 = "E-CSV-001"
E_CFG_001 = "E-CFG-001"
E_CFG_002 = "E-CFG-002"

PARSE_REASON = {
    E_PARSE_001: "解析不能",
    E_PARSE_002: "文字コード異常",
    E_PARSE_003: "アクセス拒否",
    E_PARSE_004: "解析不能",
}

SKIP_REASON = {
    E_SKIP_001: "除外条件",
    E_SKIP_002: "ネットワーク共有",
    E_SKIP_003: "初期対象外",
}


class AppError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass
class SearchUnit:
    unit_kind: str
    text: str
    sheet_name: str | None = None
    cell_address: str | None = None
    paragraph_no: int | None = None
    line_no: int | None = None
    section_no: int | None = None
    story: str | None = None
    table_no: int | None = None
    row_no: int | None = None
    col_no: int | None = None
    formula_text: str | None = None
    cached_value: str | None = None
    cache_missing: bool = False


@dataclass
class ParseOutcome:
    ok: bool
    parser_kind: str
    units: list[SearchUnit] = field(default_factory=list)
    skipped_codes: list[str] = field(default_factory=list)
    failure_code: str | None = None
    failure_reason: str | None = None


@dataclass
class Exclusion:
    match_kind: str
    pattern: str


@dataclass
class IndexInfo:
    index_id: str
    name: str
    created_at: str
    updated_at: str
    file_count: int
    parse_failure_count: int
    exclusion_count: int
    status: str
    folders: list[str] = field(default_factory=list)
    exclusions: list[Exclusion] = field(default_factory=list)


@dataclass
class OperationResult:
    ok: bool
    status: str
    message: str = ""
    code: str | None = None
    payload: Any = None


STATUS_SUCCESS = "正常完了"
STATUS_INTERRUPT = "中断"
STATUS_TIMEOUT = "タイムアウト"
STATUS_PARTIAL = "部分失敗"
STATUS_INVALID_REGEX = "不正な正規表現"
STATUS_FAILED = "失敗"
