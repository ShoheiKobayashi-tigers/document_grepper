"""Network share detection: UNC or DRIVE_REMOTE."""

from __future__ import annotations

import ctypes
import os
from pathlib import Path

DRIVE_REMOTE = 4


def is_network_share(path: str) -> bool:
    text = str(path)
    if text.startswith("\\\\") or text.startswith("//"):
        return True
    try:
        resolved = str(Path(text))
    except OSError:
        resolved = text
    if resolved.startswith("\\\\") or resolved.startswith("//"):
        return True
    drive, _ = os.path.splitdrive(os.path.abspath(text) if not text.startswith("\\\\") else text)
    if not drive:
        return False
    root = drive + "\\"
    try:
        kind = ctypes.windll.kernel32.GetDriveTypeW(root)
    except AttributeError:
        return False
    return int(kind) == DRIVE_REMOTE
