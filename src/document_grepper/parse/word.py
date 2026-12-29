"""Parse Word documents into paragraph and table-cell units. Does not launch Word."""

from __future__ import annotations

import uuid
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

from document_grepper.errors import E_PARSE_001, E_PARSE_003, E_PARSE_004, E_SKIP_003, ParseOutcome, SearchUnit
from document_grepper.parse.skip_detect import ooxml_has_out_of_scope
from document_grepper.paths import ensure_data_dirs, tmp_dir


def _iter_blocks(parent) -> list[Paragraph | Table]:
    body = parent.element.body if hasattr(parent, "element") and hasattr(parent.element, "body") else parent._element
    items: list[Paragraph | Table] = []
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            items.append(Paragraph(child, parent))
        elif child.tag == qn("w:tbl"):
            items.append(Table(child, parent))
    return items


def _paragraph_text(paragraph: Paragraph) -> str:
    return paragraph.text or ""


def _extract_container(
    container,
    *,
    story: str,
    section_no: int | None,
    paragraph_kind: str,
    units: list[SearchUnit],
    table_start: int = 1,
) -> int:
    paragraph_no = 0
    table_no = table_start - 1
    parent = container
    element_parent = container
    blocks = _iter_blocks(element_parent) if hasattr(container, "element") or hasattr(container, "_element") else []
    if not blocks and hasattr(container, "paragraphs"):
        blocks = list(container.paragraphs)
        for table in getattr(container, "tables", []):
            blocks.append(table)
    for block in blocks:
        if isinstance(block, Paragraph):
            paragraph_no += 1
            text = _paragraph_text(block)
            if not text:
                continue
            units.append(
                SearchUnit(
                    unit_kind=paragraph_kind,
                    text=text,
                    paragraph_no=paragraph_no,
                    section_no=section_no,
                    story=story,
                )
            )
        elif isinstance(block, Table):
            table_no += 1
            _extract_table(block, story=story, section_no=section_no, table_no=table_no, units=units)
    return table_no


def _extract_table(table: Table, *, story: str, section_no: int | None, table_no: int, units: list[SearchUnit]) -> None:
    for row_idx, row in enumerate(table.rows, start=1):
        for col_idx, cell in enumerate(row.cells, start=1):
            para_no = 0
            for paragraph in cell.paragraphs:
                para_no += 1
                text = _paragraph_text(paragraph)
                if not text:
                    continue
                units.append(
                    SearchUnit(
                        unit_kind="table_cell",
                        text=text,
                        paragraph_no=para_no,
                        section_no=section_no,
                        story=story,
                        table_no=table_no,
                        row_no=row_idx,
                        col_no=col_idx,
                    )
                )
            for nested in cell.tables:
                _extract_table(nested, story=story, section_no=section_no, table_no=table_no, units=units)


def _header_footer_parts(section):
    parts = [
        ("header", "header", section.header),
        ("footer", "footer", section.footer),
    ]
    if section.different_first_page_header_footer:
        parts.append(("header", "header", section.first_page_header))
        parts.append(("footer", "footer", section.first_page_footer))
    try:
        even_header = section.even_page_header
        even_footer = section.even_page_footer
        parts.append(("header", "header", even_header))
        parts.append(("footer", "footer", even_footer))
    except Exception:
        pass
    return parts


def parse_docx(path: Path) -> ParseOutcome:
    skipped: list[str] = []
    if ooxml_has_out_of_scope(path):
        skipped.append(E_SKIP_003)
    try:
        document = Document(str(path))
    except PermissionError:
        return ParseOutcome(False, "word", failure_code=E_PARSE_003, failure_reason="アクセス拒否")
    except Exception:
        return ParseOutcome(False, "word", failure_code=E_PARSE_001, failure_reason="解析不能")
    units: list[SearchUnit] = []
    try:
        _extract_container(
            document,
            story="body",
            section_no=None,
            paragraph_kind="paragraph",
            units=units,
        )
        for section_no, section in enumerate(document.sections, start=1):
            for story, kind, part in _header_footer_parts(section):
                if part is None:
                    continue
                if getattr(part, "is_linked_to_previous", False):
                    continue
                _extract_container(
                    part,
                    story=story,
                    section_no=section_no,
                    paragraph_kind=kind,
                    units=units,
                )
    except Exception:
        return ParseOutcome(False, "word", failure_code=E_PARSE_001, failure_reason="解析不能")
    return ParseOutcome(True, "word", units=units, skipped_codes=skipped)


def parse_doc(path: Path) -> ParseOutcome:
    ensure_data_dirs()
    tmp_path = tmp_dir() / f"{uuid.uuid4().hex}.docx"
    try:
        from doc2docx import convert

        convert(path, tmp_path)
        outcome = parse_docx(tmp_path)
        if not outcome.ok:
            return ParseOutcome(False, "word", failure_code=E_PARSE_004, failure_reason="解析不能")
        outcome.parser_kind = "word"
        return outcome
    except PermissionError:
        return ParseOutcome(False, "word", failure_code=E_PARSE_003, failure_reason="アクセス拒否")
    except Exception:
        return ParseOutcome(False, "word", failure_code=E_PARSE_004, failure_reason="解析不能")
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def parse_word(path: Path) -> ParseOutcome:
    if path.suffix.lower() == ".doc":
        return parse_doc(path)
    return parse_docx(path)
