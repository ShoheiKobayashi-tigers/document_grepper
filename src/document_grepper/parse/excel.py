"""Parse Excel workbooks into cell search units. Does not launch Excel or recalculate."""

from __future__ import annotations

from pathlib import Path

import openpyxl
import xlrd
from openpyxl.utils import get_column_letter

from document_grepper.errors import E_PARSE_001, E_PARSE_003, E_SKIP_003, ParseOutcome, SearchUnit
from document_grepper.parse.skip_detect import ooxml_has_out_of_scope
from document_grepper.parse.values import combine_formula_text, stringify_cached
from document_grepper.parse.xls_formulas import load_xls_formulas


def _cell_address(row: int, col: int) -> str:
    return f"{get_column_letter(col)}{row}"


def _open_error(exc: Exception) -> ParseOutcome:
    if isinstance(exc, PermissionError):
        return ParseOutcome(False, "excel", failure_code=E_PARSE_003, failure_reason="アクセス拒否")
    return ParseOutcome(False, "excel", failure_code=E_PARSE_001, failure_reason="解析不能")


def parse_xlsx(path: Path) -> ParseOutcome:
    skipped: list[str] = []
    if ooxml_has_out_of_scope(path):
        skipped.append(E_SKIP_003)
    try:
        values_wb = openpyxl.load_workbook(path, data_only=True, read_only=True, keep_vba=False)
        formula_wb = openpyxl.load_workbook(path, data_only=False, read_only=True, keep_vba=False)
    except PermissionError as exc:
        return _open_error(exc)
    except Exception as exc:
        return _open_error(exc)
    units: list[SearchUnit] = []
    try:
        for sheet_name in formula_wb.sheetnames:
            formula_ws = formula_wb[sheet_name]
            value_ws = values_wb[sheet_name] if sheet_name in values_wb.sheetnames else None
            value_rows = {}
            if value_ws is not None:
                for r_idx, row in enumerate(value_ws.iter_rows(), start=1):
                    for c_idx, cell in enumerate(row, start=1):
                        value_rows[(r_idx, c_idx)] = getattr(cell, "value", None)
            for r_idx, row in enumerate(formula_ws.iter_rows(), start=1):
                for c_idx, cell in enumerate(row, start=1):
                    formula_raw = getattr(cell, "value", None)
                    cached_raw = value_rows.get((r_idx, c_idx))
                    formula_text = None
                    cached_text = stringify_cached(cached_raw)
                    cache_missing = False
                    if isinstance(formula_raw, str) and formula_raw.startswith("="):
                        formula_text = formula_raw
                        if cached_raw is None or cached_text == "":
                            cache_missing = True
                            cached_text = None
                    else:
                        if cached_text is None:
                            cached_text = stringify_cached(formula_raw)
                    text = combine_formula_text(cached_text, formula_text)
                    if not text:
                        continue
                    units.append(
                        SearchUnit(
                            unit_kind="cell",
                            text=text,
                            sheet_name=sheet_name,
                            cell_address=_cell_address(r_idx, c_idx),
                            formula_text=formula_text,
                            cached_value=cached_text,
                            cache_missing=cache_missing,
                        )
                    )
    except Exception as exc:
        return _open_error(exc)
    finally:
        values_wb.close()
        formula_wb.close()
    return ParseOutcome(True, "excel", units=units, skipped_codes=skipped)


def _xls_cached(cell: xlrd.sheet.Cell, book: xlrd.book.Book) -> str | None:
    if cell.ctype in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK):
        return None
    if cell.ctype == xlrd.XL_CELL_DATE:
        try:
            dt = xlrd.xldate_as_datetime(cell.value, book.datemode)
            return stringify_cached(dt)
        except Exception:
            return stringify_cached(cell.value)
    if cell.ctype == xlrd.XL_CELL_BOOLEAN:
        return "TRUE" if cell.value else "FALSE"
    if cell.ctype == xlrd.XL_CELL_ERROR:
        return stringify_cached(cell.value)
    return stringify_cached(cell.value)


def parse_xls(path: Path) -> ParseOutcome:
    skipped: list[str] = []
    try:
        book = xlrd.open_workbook(str(path), formatting_info=False, on_demand=False)
    except PermissionError as exc:
        return _open_error(exc)
    except Exception as exc:
        return _open_error(exc)
    try:
        formulas = load_xls_formulas(path)
    except Exception:
        formulas = {}
    units: list[SearchUnit] = []
    try:
        for sheet_index in range(book.nsheets):
            sheet = book.sheet_by_index(sheet_index)
            if getattr(sheet, "cell_note_map", None):
                if E_SKIP_003 not in skipped:
                    skipped.append(E_SKIP_003)
            for rowx in range(sheet.nrows):
                for colx in range(sheet.ncols):
                    cell = sheet.cell(rowx, colx)
                    formula_text = formulas.get((sheet_index, rowx, colx))
                    cached_text = _xls_cached(cell, book)
                    cache_missing = False
                    if formula_text:
                        if not cached_text:
                            cache_missing = True
                            cached_text = None
                    text = combine_formula_text(cached_text, formula_text)
                    if not text:
                        continue
                    units.append(
                        SearchUnit(
                            unit_kind="cell",
                            text=text,
                            sheet_name=sheet.name,
                            cell_address=_cell_address(rowx + 1, colx + 1),
                            formula_text=formula_text,
                            cached_value=cached_text,
                            cache_missing=cache_missing,
                        )
                    )
        if _xls_has_drawing_or_embed(path) and E_SKIP_003 not in skipped:
            skipped.append(E_SKIP_003)
    except Exception as exc:
        book.release_resources()
        return _open_error(exc)
    book.release_resources()
    return ParseOutcome(True, "excel", units=units, skipped_codes=skipped)


def _xls_has_drawing_or_embed(path: Path) -> bool:
    try:
        data = path.read_bytes()
    except OSError:
        return False
    # BIFF opcodes: MSODRAWING 0x00EC, OBJ 0x005D, IMDATA 0x007F. Best-effort scan.
    markers = (b"\xec\x00", b"\x5d\x00", b"\x7f\x00")
    return any(marker in data for marker in markers)


def parse_excel(path: Path) -> ParseOutcome:
    suffix = path.suffix.lower()
    if suffix == ".xls":
        return parse_xls(path)
    return parse_xlsx(path)
