# -*- mode: python ; coding: utf-8 -*-
# Folder-form PyInstaller build. Qt / PySide6 DLLs stay replaceable files.
# GitHub Releases assembly is process 7.

from PyInstaller.utils.hooks import collect_all

datas = []
binaries = []
hiddenimports = ["doc2docx", "openpyxl", "xlrd", "docx"]
tmp_ret = collect_all("PySide6")
datas += tmp_ret[0]
binaries += tmp_ret[1]
hiddenimports += tmp_ret[2]

a = Analysis(
    ["../src/document_grepper/app.py"],
    pathex=["../src"],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="document_grepper",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="document_grepper",
)
