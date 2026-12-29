"""Detect comments, drawings, and embedded objects without extracting their text."""

from __future__ import annotations

import zipfile
from pathlib import Path


def ooxml_has_out_of_scope(path: Path) -> bool:
    try:
        with zipfile.ZipFile(path, "r") as zf:
            names = [name.replace("\\", "/").lower() for name in zf.namelist()]
    except (OSError, zipfile.BadZipFile):
        return False
    markers = (
        "xl/comments",
        "xl/threadedcomments",
        "xl/drawings/",
        "xl/embeddings/",
        "xl/charts/",
        "word/comments",
        "word/embeddings/",
        "word/drawings/",
    )
    if any(any(marker in name for marker in markers) for name in names):
        return True
    xml_targets = [name for name in names if name.endswith(".xml") and (name.startswith("word/") or name.startswith("xl/"))]
    try:
        with zipfile.ZipFile(path, "r") as zf:
            for name in xml_targets:
                if name.endswith("comments.xml") or "/comments" in name:
                    return True
                if not (name.startswith("word/") or name.startswith("xl/worksheets/") or name.startswith("xl/drawings/")):
                    continue
                try:
                    data = zf.read(name)
                except KeyError:
                    continue
                lowered = data.lower()
                if b"w:drawing" in lowered or b"w:object" in lowered or b"w:pict" in lowered:
                    return True
                if b"<drawing" in lowered or b"oleobject" in lowered or b"v:shape" in lowered:
                    return True
    except (OSError, zipfile.BadZipFile):
        return False
    return False
