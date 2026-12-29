from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.comments import Comment
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.table import Table, TableStyleInfo
from docx import Document

from document_grepper.parse import parse_file
from document_grepper.parse.encoding import detect_encoding
from document_grepper.parse.network import is_network_share


def test_detect_encoding_utf8_bom_utf8_cp932():
    assert detect_encoding("あ".encode("utf-8-sig")) == "utf-8-sig"
    assert detect_encoding("abc".encode("utf-8")) == "utf-8"
    assert detect_encoding("あ".encode("cp932")) == "cp932"


def test_text_lines_and_empty_line(tmp_path: Path, data_home):
    path = tmp_path / "a.txt"
    path.write_bytes("CUSTOMER_ID\n\n日本語\n".encode("utf-8"))
    outcome = parse_file(path)
    assert outcome.ok
    assert [u.line_no for u in outcome.units] == [1, 2, 3]
    assert outcome.units[0].text == "CUSTOMER_ID"
    assert outcome.units[1].text == ""


def test_text_cp932_and_invalid(tmp_path: Path, data_home):
    ok = tmp_path / "cp.txt"
    ok.write_bytes("検索".encode("cp932"))
    assert parse_file(ok).ok
    bad = tmp_path / "bad.txt"
    bad.write_bytes(b"\x81")
    outcome = parse_file(bad)
    assert not outcome.ok
    assert outcome.failure_reason == "文字コード異常"


def test_excel_cell_hidden_formula_and_comment(tmp_path: Path, data_home):
    path = tmp_path / "book.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Main"
    ws["A1"] = "CUSTOMER_ID"
    ws["B1"] = "=A1"
    hidden = wb.create_sheet("Hidden")
    hidden.sheet_state = "hidden"
    hidden["C3"] = "hidden-hit"
    ws["A1"].comment = Comment("comment-text", "me")
    wb.save(path)
    before = path.stat().st_mtime_ns
    outcome = parse_file(path)
    after = path.stat().st_mtime_ns
    assert outcome.ok
    assert before == after
    texts = {(u.sheet_name, u.cell_address): u for u in outcome.units}
    assert texts[("Main", "A1")].text == "CUSTOMER_ID"
    assert "Hidden" in {u.sheet_name for u in outcome.units}
    formula_unit = texts[("Main", "B1")]
    assert formula_unit.formula_text == "=A1"
    assert formula_unit.cache_missing
    assert "E-SKIP-003" in outcome.skipped_codes
    assert all("comment-text" not in u.text for u in outcome.units)


def test_word_paragraph_table_header(tmp_path: Path, data_home):
    path = tmp_path / "doc.docx"
    doc = Document()
    doc.add_paragraph("本文ヒット")
    table = doc.add_table(rows=1, cols=1)
    table.cell(0, 0).text = "表ヒット"
    section = doc.sections[0]
    section.header.paragraphs[0].text = "ヘッダーヒット"
    section.footer.paragraphs[0].text = "フッターヒット"
    doc.save(path)
    outcome = parse_file(path)
    assert outcome.ok
    kinds = {u.unit_kind for u in outcome.units}
    texts = {u.text for u in outcome.units}
    assert "本文ヒット" in texts
    assert "表ヒット" in texts
    assert "ヘッダーヒット" in texts
    assert "フッターヒット" in texts
    assert "paragraph" in kinds
    assert "table_cell" in kinds
    assert "header" in kinds
    assert "footer" in kinds


def test_unc_is_network_share():
    assert is_network_share(r"\\server\share\folder")


def test_doc_conversion_failure_is_parse_failure(tmp_path: Path, data_home):
    path = tmp_path / "broken.doc"
    path.write_bytes(b"not-a-doc")
    outcome = parse_file(path)
    assert not outcome.ok
    assert outcome.failure_code == "E-PARSE-004"

