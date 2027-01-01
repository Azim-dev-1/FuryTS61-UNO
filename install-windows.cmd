@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32 else 1)" >nul 2>nul
  if not errorlevel 1 (
    py -3.12 -m venv .venv
  ) else (
    python -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32 else 1)" >nul 2>nul
    if errorlevel 1 (
      echo Python 3.12 x64 was not found. Install it from https://www.python.org/downloads/windows/
      echo Enable "Add python.exe to PATH" in the installer, then run this script again.
      goto failure
    )
    python -m venv .venv
  )
  if errorlevel 1 goto failure
)
".venv\Scripts\python.exe" -m pip install -r requirements-windows.txt
if errorlevel 1 goto failure
echo Installation complete. Run launch-windows.cmd.
pause
exit /b 0
:failure
echo Installation failed. Check that Python 3.12 x64 with Tcl/Tk is installed.
pause
exit /b 1
