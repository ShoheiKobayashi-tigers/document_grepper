"""Extract .xls formula text by walking BIFF FORMULA records."""

from __future__ import annotations

from pathlib import Path

import xlrd
from xlrd.biffh import XL_BOF, XL_EOF, XL_FORMULA_OPCODES
from xlrd.formula import FMLA_TYPE_CELL, decompile_formula


def load_xls_formulas(path: str | Path) -> dict[tuple[int, int, int], str]:
    book = xlrd.open_workbook(str(path), formatting_info=False, on_demand=True)
    mem = book.mem
    if not mem:
        book.release_resources()
        return {}
    formulas: dict[tuple[int, int, int], str] = {}
    pos = book.base
    sheet_index = -1
    in_sheet = False
    length = book.base + book.stream_len
    while pos + 4 <= length:
        opcode = int.from_bytes(mem[pos : pos + 2], "little")
        rec_len = int.from_bytes(mem[pos + 2 : pos + 4], "little")
        start = pos + 4
        end = start + rec_len
        if end > length:
            break
        data = mem[start:end]
        pos = end
        if opcode == XL_BOF and rec_len >= 4:
            dt = int.from_bytes(data[2:4], "little")
            if dt == 0x0010:
                sheet_index += 1
                in_sheet = True
            else:
                in_sheet = False
            continue
        if opcode == XL_EOF:
            in_sheet = False
            continue
        if not in_sheet or opcode not in XL_FORMULA_OPCODES or rec_len < 22:
            continue
        rowx = int.from_bytes(data[0:2], "little")
        colx = int.from_bytes(data[2:4], "little")
        fmlalen = int.from_bytes(data[20:22], "little")
        tokens = data[22 : 22 + fmlalen]
        try:
            text = decompile_formula(
                book,
                tokens,
                fmlalen,
                FMLA_TYPE_CELL,
                browx=rowx,
                bcolx=colx,
            ) or ""
        except Exception:
            text = ""
        if text:
            if not str(text).startswith("="):
                text = "=" + str(text)
            formulas[(sheet_index, rowx, colx)] = str(text)
    book.release_resources()
    return formulas
