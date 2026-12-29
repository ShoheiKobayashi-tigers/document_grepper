"""Parse text and source files as numbered lines."""

from __future__ import annotations

from pathlib import Path

from document_grepper.errors import E_PARSE_002, E_PARSE_003, ParseOutcome, SearchUnit
from document_grepper.parse.encoding import EncodingError, decode_text


def parse_text(path: Path) -> ParseOutcome:
    try:
        raw = path.read_bytes()
    except PermissionError:
        return ParseOutcome(False, "text", failure_code=E_PARSE_003, failure_reason="アクセス拒否")
    except OSError:
        return ParseOutcome(False, "text", failure_code=E_PARSE_003, failure_reason="アクセス拒否")
    try:
        text = decode_text(raw)
    except EncodingError:
        return ParseOutcome(False, "text", failure_code=E_PARSE_002, failure_reason="文字コード異常")
    lines = text.splitlines()
    units = [
        SearchUnit(unit_kind="line", text=line, line_no=index)
        for index, line in enumerate(lines, start=1)
    ]
    return ParseOutcome(True, "text", units=units)
