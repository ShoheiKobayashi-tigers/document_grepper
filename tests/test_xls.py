from pathlib import Path

import xlwt

from document_grepper.parse import parse_file


def test_xls_formula_and_hidden(tmp_path: Path, data_home):
    path = tmp_path / "old.xls"
    book = xlwt.Workbook()
    sheet = book.add_sheet("Main")
    sheet.write(0, 0, "CUSTOMER_ID")
    sheet.write(1, 0, xlwt.Formula("A1"))
    hidden = book.add_sheet("Hidden")
    hidden.visibility = 1
    hidden.write(0, 0, "hidden-xls")
    book.save(str(path))
    outcome = parse_file(path)
    assert outcome.ok
    texts = {(u.sheet_name, u.cell_address): u for u in outcome.units}
    assert texts[("Main", "A1")].text == "CUSTOMER_ID"
    formula_unit = texts[("Main", "A2")]
    assert formula_unit.formula_text
    assert "A1" in formula_unit.formula_text
    assert formula_unit.cache_missing
    assert "Hidden" in {u.sheet_name for u in outcome.units}
