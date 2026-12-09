# -*- mode: python ; coding: utf-8 -*-
# Build:  .venv\Scripts\pyinstaller KeygenPlayer2000.spec --noconfirm
from pathlib import Path

root = Path(SPECPATH)
dlls = [(str(p), "lib") for p in (root / "lib").glob("*.dll")]

a = Analysis(
    ["main.py"],
    pathex=[str(root)],
    binaries=dlls,
    datas=[
        (str(root / "data" / "catalog.json.gz"), "data"),
        (str(root / "assets" / "icon.ico"), "assets"),
    ],
    hiddenimports=[],
    excludes=["tkinter", "unittest", "pydoc", "PySide6.QtNetwork", "PySide6.QtQml",
              "PySide6.QtQuick", "PySide6.QtSql", "PySide6.QtTest", "PySide6.QtOpenGL"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="KeygenPlayer2000",
    icon=str(root / "assets" / "icon.ico"),
    console=False,
    upx=False,
    disable_windowed_traceback=False,
)
