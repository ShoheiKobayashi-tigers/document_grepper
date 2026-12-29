"""Path exclusion matching. File contents are not inspected."""

from __future__ import annotations

from pathlib import Path

from document_grepper.errors import Exclusion


def _as_exclusion(item: Exclusion | dict[str, str]) -> Exclusion:
    if isinstance(item, Exclusion):
        return item
    return Exclusion(item["match_kind"], item["pattern"])


def is_excluded(path: str, common: list, individual: list) -> bool:
    full = str(path)
    lowered = full.lower()
    parts = Path(full).parts
    folder_names = [part.lower() for part in parts[:-1]]
    for raw in list(common) + list(individual):
        item = _as_exclusion(raw)
        pattern = item.pattern.lower()
        if not pattern:
            continue
        if item.match_kind == "folder_name":
            if pattern in folder_names:
                return True
        else:
            if pattern in lowered:
                return True
    return False
