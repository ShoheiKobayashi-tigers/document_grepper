"""Extract search units from a file. Original files are opened read-only."""

from __future__ import annotations

from pathlib import Path

from document_grepper.config import OFFICE_EXTENSIONS, allowed_text_extensions
from document_grepper.errors import E_PARSE_001, E_PARSE_003, ParseOutcome
from document_grepper.parse.encoding import detect_encoding
from document_grepper.parse.excel import parse_excel
from document_grepper.parse.network import is_network_share
from document_grepper.parse.text import parse_text
from document_grepper.parse.word import parse_word

__all__ = ["parse_file", "detect_encoding", "is_network_share"]


def parser_kind_for(path: Path, text_extensions: set[str] | None = None) -> str | None:
    suffix = path.suffix.lower()
    if suffix in {".xlsx", ".xlsm", ".xls"}:
        return "excel"
    if suffix in {".docx", ".doc"}:
        return "word"
    allowed = text_extensions if text_extensions is not None else allowed_text_extensions()
    if suffix in allowed:
        return "text"
    return None


def parse_file(path: str | Path, text_extensions: set[str] | None = None) -> ParseOutcome:
    file_path = Path(path)
    kind = parser_kind_for(file_path, text_extensions)
    if kind is None:
        return ParseOutcome(False, "unknown", failure_code=E_PARSE_001, failure_reason="解析不能")
    if not file_path.exists():
        return ParseOutcome(False, kind, failure_code=E_PARSE_001, failure_reason="解析不能")
    try:
        with file_path.open("rb"):
            pass
    except PermissionError:
        return ParseOutcome(False, kind, failure_code=E_PARSE_003, failure_reason="アクセス拒否")
    except OSError:
        return ParseOutcome(False, kind, failure_code=E_PARSE_003, failure_reason="アクセス拒否")
    if kind == "excel":
        return parse_excel(file_path)
    if kind == "word":
        return parse_word(file_path)
    return parse_text(file_path)
