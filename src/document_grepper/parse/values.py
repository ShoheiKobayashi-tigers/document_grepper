"""Stringify cached Excel values without applying display formats."""

from __future__ import annotations

from datetime import date, datetime, time


def stringify_cached(value: object) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, datetime):
        return value.isoformat(sep=" ", timespec="seconds")
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, time):
        return value.isoformat(timespec="seconds")
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return format(value, ".15g")
    text = str(value)
    return text


def combine_formula_text(cached: str | None, formula: str | None) -> str:
    parts = [part for part in (cached, formula) if part]
    return "\n".join(parts)
