# -*- mode: python ; coding: utf-8 -*-
import platform
import runpy
import struct
import sys
from pathlib import Path

from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo, StringFileInfo, StringStruct, StringTable,
    VarFileInfo, VarStruct, VSVersionInfo,
)

if sys.platform != "win32" or struct.calcsize("P") != 8 or platform.machine().upper() not in ("AMD64", "X86_64"):
    raise SystemExit("Build with native x64 Python on Windows for this distribution.")

root = Path(SPEC).resolve().parent.parent
source = root / "src" / "phasor_calculator"
version = runpy.run_path(str(source / "__init__.py"))["__version__"]
version_tuple = (*map(int, version.split(".")), 0)
name = f"PhasorCalculator-v{version}-windows-x64"
icon = source / "assets" / "icon.ico"
metadata = VSVersionInfo(
    ffi=FixedFileInfo(filevers=version_tuple, prodvers=version_tuple, mask=0x3F,
                      flags=0, OS=0x40004, fileType=1, subtype=0, date=(0, 0)),
    kids=[
        StringFileInfo([StringTable("040904B0", [
            StringStruct("FileDescription", "Phasor Calculator"),
            StringStruct("FileVersion", version),
            StringStruct("ProductName", "Phasor Calculator"),
            StringStruct("ProductVersion", version),
            StringStruct("OriginalFilename", name + ".exe"),
            StringStruct("LegalCopyright", "© 2025–2026 Pedro Akio Sakuma"),
        ])]),
        VarFileInfo([VarStruct("Translation", [1033, 1200])]),
    ],
)
analysis = Analysis(
    [str(source / "__main__.py")], pathex=[str(source.parent)],
    datas=[(str(icon), "phasor_calculator/assets")],
    hooksconfig={"matplotlib": {"backends": ["TkAgg"]}},
)
exe = EXE(PYZ(analysis.pure), analysis.scripts, analysis.binaries, analysis.datas,
          name=name, console=False, upx=False, icon=str(icon), version=metadata)
