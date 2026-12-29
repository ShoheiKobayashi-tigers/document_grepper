from __future__ import annotations

from pathlib import Path
from threading import Event

from document_grepper.csv_export import CsvOptions, FORMAT_FILE, FORMAT_HIT, FORMAT_KEYWORD, FORMAT_KEYWORD_AGG, write_csv
from document_grepper.errors import Exclusion
from document_grepper.index import create_index, delete_index, diff_update, is_excluded, list_indexes, rebuild
from document_grepper.index.store import current_db, work_db
from document_grepper.search import SearchRequest, search


def _write_tree(root: Path) -> None:
    (root / "src").mkdir()
    (root / "src" / "a.py").write_text("CUSTOMER_ID = 1\nTOM\n日本語\n", encoding="utf-8")
    (root / "src" / "skip_me.py").write_text("SECRET\n", encoding="utf-8")
    (root / "backup").mkdir()
    (root / "backup" / "old.py").write_text("CUSTOMER_ID\n", encoding="utf-8")
    (root / "name_TOM.txt").write_text("no-content-hit\n", encoding="utf-8")


def test_exclusion_case_insensitive_and_folder_name():
    assert is_excluded(r"C:\Work\Backup\a.py", [Exclusion("path_substring", "\\backup\\")], [])
    assert is_excluded(r"C:\Work\temp\a.py", [], [Exclusion("folder_name", "TEMP")])
    assert not is_excluded(r"C:\Work\src\a.py", [Exclusion("folder_name", "temp")], [])


def test_create_search_csv_and_filename(tmp_path: Path, data_home):
    src = tmp_path / "proj"
    src.mkdir()
    _write_tree(src)
    original = (src / "src" / "a.py").read_bytes()
    mtime = (src / "src" / "a.py").stat().st_mtime_ns
    created = create_index("案件A", [str(src)], [Exclusion("folder_name", "backup")])
    assert created.ok, created.message
    info = created.payload
    assert info.file_count >= 2
    assert info.exclusion_count >= 1
    result = search(SearchRequest([info.index_id], "TOM\nCUSTOMER_ID", regex=False, case_sensitive=False))
    assert result.status == "正常完了"
    assert result.csv_allowed
    kinds = {(h.hit_kind, h.keyword, Path(h.full_path).name) for h in result.hits}
    assert ("内容", "TOM", "a.py") in kinds
    assert ("内容", "CUSTOMER_ID", "a.py") in kinds
    assert ("ファイル名", "TOM", "name_TOM.txt") in kinds
    assert all(Path(h.full_path).name != "old.py" for h in result.hits)
    dest = tmp_path / "out.csv"
    write_csv(result, CsvOptions(format_id=FORMAT_HIT, header=True), dest)
    text = dest.read_text(encoding="utf-8-sig")
    assert "ヒット種別" in text
    assert "ファイル名" in text
    write_csv(result, CsvOptions(format_id=FORMAT_KEYWORD), tmp_path / "k.csv")
    write_csv(result, CsvOptions(format_id=FORMAT_FILE), tmp_path / "f.csv")
    file_csv = (tmp_path / "f.csv").read_text(encoding="utf-8-sig")
    assert "TOM; CUSTOMER_ID" in file_csv or "CUSTOMER_ID; TOM" in file_csv
    write_csv(result, CsvOptions(format_id=FORMAT_KEYWORD_AGG), tmp_path / "a.csv")
    assert (src / "src" / "a.py").read_bytes() == original
    assert (src / "src" / "a.py").stat().st_mtime_ns == mtime


def test_regex_does_not_search_filename_and_invalid(tmp_path: Path, data_home):
    src = tmp_path / "proj"
    src.mkdir()
    (src / "TOM.txt").write_text("zzz\n", encoding="utf-8")
    created = create_index("rx", [str(src)], [])
    bad = search(SearchRequest([created.payload.index_id], "(", regex=True))
    assert bad.status == "不正な正規表現"
    assert not bad.csv_allowed
    ok = search(SearchRequest([created.payload.index_id], "TOM", regex=True))
    assert ok.status == "正常完了"
    assert all(h.hit_kind == "内容" for h in ok.hits)


def test_csv_zero_hits(tmp_path: Path, data_home):
    src = tmp_path / "proj"
    src.mkdir()
    (src / "a.txt").write_text("abc\n", encoding="utf-8")
    created = create_index("z", [str(src)], [])
    result = search(SearchRequest([created.payload.index_id], "NOHIT"))
    dest = tmp_path / "zero.csv"
    write_csv(result, CsvOptions(format_id=FORMAT_HIT, header=True), dest)
    lines = dest.read_text(encoding="utf-8-sig").splitlines()
    assert len(lines) == 1
    dest2 = tmp_path / "zero2.csv"
    write_csv(result, CsvOptions(format_id=FORMAT_HIT, header=False), dest2)
    assert dest2.read_text(encoding="utf-8-sig") == ""


def test_duplicate_name_and_delete_keeps_original(tmp_path: Path, data_home):
    src = tmp_path / "proj"
    src.mkdir()
    target = src / "a.txt"
    target.write_text("hello\n", encoding="utf-8")
    first = create_index("same", [str(src)], [])
    second = create_index("same", [str(src)], [])
    assert first.ok
    assert not second.ok
    delete_index(first.payload.index_id)
    assert target.exists()
    assert list_indexes() == []


def test_diff_and_rebuild_and_interrupt_keeps_index(tmp_path: Path, data_home):
    src = tmp_path / "proj"
    src.mkdir()
    (src / "a.txt").write_text("alpha\n", encoding="utf-8")
    created = create_index("d", [str(src)], [])
    index_id = created.payload.index_id
    (src / "b.txt").write_text("beta\n", encoding="utf-8")
    updated = diff_update(index_id)
    assert updated.ok
    found = search(SearchRequest([index_id], "beta"))
    assert any(Path(h.full_path).name == "b.txt" for h in found.hits)
    rebuilt = rebuild(index_id)
    assert rebuilt.ok
    cancel = Event()
    cancel.set()
    interrupted = diff_update(index_id, cancel=cancel)
    assert interrupted.status == "中断"
    assert current_db(index_id).exists()
    assert not work_db(index_id).exists()
    still = search(SearchRequest([index_id], "alpha"))
    assert still.status == "正常完了"
    assert still.hits


def test_cross_index_partial_failure(tmp_path: Path, data_home):
    src = tmp_path / "proj"
    src.mkdir()
    (src / "a.txt").write_text("alpha\n", encoding="utf-8")
    created = create_index("one", [str(src)], [])
    result = search(SearchRequest([created.payload.index_id, "missing-id"], "alpha"))
    assert result.status == "部分失敗"
    assert not result.csv_allowed


def test_regex_timeout(tmp_path: Path, data_home):
    src = tmp_path / "proj"
    src.mkdir()
    (src / "a.txt").write_text("a" * 30 + "!\n", encoding="utf-8")
    created = create_index("t", [str(src)], [])
    result = search(
        SearchRequest(
            [created.payload.index_id],
            r"(a+)+$",
            regex=True,
            timeout_sec=0.2,
        )
    )
    assert result.status == "タイムアウト"
    assert not result.csv_allowed
