# Build the Windows executable

Use native 64-bit Python 3.13 with Tk on Windows. From the repository root in PowerShell:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r packaging/windows-requirements.txt
.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm packaging/windows.spec
.venv\Scripts\python.exe packaging/windows_notices.py
Get-FileHash -Algorithm SHA256 dist\PhasorCalculator-v3.0.0-windows-x64.exe
```

The windowed one-file build derives its filename and Windows file and product versions from the package. Dependencies are pinned for repeatable builds. Generated files go under `build/` and `dist/`. Before distributing, launch the executable independently of the source tree and exercise voltage changes, both equipment modes, cancelled edits, the diagram, and window resizing. Include application and dependency license notices with binary distributions.
