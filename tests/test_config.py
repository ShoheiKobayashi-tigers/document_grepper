from document_grepper.config import parse_exclusion_lines, parse_extension_lines
from document_grepper.errors import AppError


def test_exclusion_prefixes():
    items = parse_exclusion_lines("フルパス包含: \\backup\\\nフォルダ名: temp\nplain\n\n")
    assert items[0].match_kind == "path_substring"
    assert items[1].match_kind == "folder_name"
    assert items[2].pattern == "plain"


def test_reject_office_extension():
    try:
        parse_extension_lines(".xlsx")
        assert False
    except AppError as exc:
        assert exc.code == "E-CFG-002"
    assert parse_extension_lines("md") == [".md"]
