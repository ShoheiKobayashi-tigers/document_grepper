"""Detect UTF-8 BOM, UTF-8, then CP932. Never replace undecodable bytes."""

from __future__ import annotations


class EncodingError(ValueError):
    pass


def detect_encoding(raw: bytes) -> str:
    if raw.startswith(b"\xef\xbb\xbf"):
        try:
            raw.decode("utf-8-sig")
            return "utf-8-sig"
        except UnicodeDecodeError as exc:
            raise EncodingError("UTF-8 BOM の本文を読めません。") from exc
    try:
        raw.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        pass
    try:
        raw.decode("cp932")
        return "cp932"
    except UnicodeDecodeError as exc:
        raise EncodingError("対応外の文字コードです。") from exc


def decode_text(raw: bytes) -> str:
    encoding = detect_encoding(raw)
    return raw.decode(encoding)
