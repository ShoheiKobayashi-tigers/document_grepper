"""Settings load/save, exclusion line parsing, extra text extensions."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from document_grepper.errors import E_CFG_001, E_CFG_002, AppError, Exclusion
from document_grepper.paths import ensure_data_dirs, settings_path

BUILTIN_TEXT_EXTENSIONS = {
    ".java",
    ".cbl",
    ".cob",
    ".cpy",
    ".sql",
    ".bat",
    ".cmd",
    ".sh",
    ".ps1",
    ".py",
    ".html",
    ".css",
    ".js",
    ".ts",
    ".tsx",
    ".xml",
    ".json",
    ".yaml",
    ".yml",
    ".properties",
    ".txt",
    ".csv",
    ".log",
}

OFFICE_EXTENSIONS = {".xlsx", ".xlsm", ".xls", ".docx", ".doc"}

DEFAULT_SETTINGS: dict[str, Any] = {
    "last_index_ids": [],
    "common_exclusions": [],
    "text_extensions": [],
}


def empty_settings() -> dict[str, Any]:
    return {
        "last_index_ids": [],
        "common_exclusions": [],
        "text_extensions": [],
    }


def load_settings() -> dict[str, Any]:
    ensure_data_dirs()
    path = settings_path()
    if not path.exists():
        settings = empty_settings()
        save_settings(settings)
        return settings
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    settings = empty_settings()
    settings["last_index_ids"] = list(data.get("last_index_ids") or [])
    settings["common_exclusions"] = list(data.get("common_exclusions") or [])
    settings["text_extensions"] = list(data.get("text_extensions") or [])
    return settings


def save_settings(settings: dict[str, Any]) -> None:
    ensure_data_dirs()
    path = settings_path()
    tmp = path.with_suffix(".json.tmp")
    try:
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(settings, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp, path)
    except OSError as exc:
        if tmp.exists():
            tmp.unlink(missing_ok=True)
        raise AppError(E_CFG_001, "設定の保存に失敗しました。") from exc


def parse_exclusion_lines(text: str) -> list[Exclusion]:
    result: list[Exclusion] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("フルパス包含:"):
            pattern = line[len("フルパス包含:") :].strip()
            if pattern:
                result.append(Exclusion("path_substring", pattern))
            continue
        if line.startswith("フォルダ名:"):
            pattern = line[len("フォルダ名:") :].strip()
            if pattern:
                result.append(Exclusion("folder_name", pattern))
            continue
        result.append(Exclusion("path_substring", line))
    return result


def format_exclusion_lines(exclusions: list[Exclusion] | list[dict[str, str]]) -> str:
    lines: list[str] = []
    for item in exclusions:
        if isinstance(item, Exclusion):
            kind, pattern = item.match_kind, item.pattern
        else:
            kind, pattern = item["match_kind"], item["pattern"]
        if kind == "folder_name":
            lines.append(f"フォルダ名: {pattern}")
        else:
            lines.append(f"フルパス包含: {pattern}")
    return "\n".join(lines)


def exclusions_from_settings(settings: dict[str, Any]) -> list[Exclusion]:
    result: list[Exclusion] = []
    for item in settings.get("common_exclusions") or []:
        result.append(Exclusion(item["match_kind"], item["pattern"]))
    return result


def normalize_extension(value: str) -> str:
    text = value.strip().lower()
    if not text:
        raise AppError(E_CFG_002, "追加できない拡張子です。")
    if not text.startswith("."):
        text = "." + text
    if text == "." or any(ch in text[1:] for ch in r"\/:*?\"<>| ."):
        raise AppError(E_CFG_002, "追加できない拡張子です。")
    if not text[1:].replace("_", "").isalnum():
        raise AppError(E_CFG_002, "追加できない拡張子です。")
    return text


def parse_extension_lines(text: str) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        ext = normalize_extension(line)
        if ext in OFFICE_EXTENSIONS or ext in BUILTIN_TEXT_EXTENSIONS:
            raise AppError(E_CFG_002, "追加できない拡張子です。")
        if ext not in seen:
            seen.add(ext)
            result.append(ext)
    return result


def allowed_text_extensions(settings: dict[str, Any] | None = None) -> set[str]:
    settings = settings or load_settings()
    extra = {normalize_extension(x) if not str(x).startswith(".") else str(x).lower() for x in settings.get("text_extensions") or []}
    return set(BUILTIN_TEXT_EXTENSIONS) | extra


def target_extensions(settings: dict[str, Any] | None = None) -> set[str]:
    return OFFICE_EXTENSIONS | allowed_text_extensions(settings)
