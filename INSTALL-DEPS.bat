@echo off
chcp 65001 >nul
title Install Python Dependencies
cd /d "%~dp0"
rem ---- Locate a REAL Python 3 (skip the Microsoft Store alias) ----
call "%~dp0_SET-PY.bat"
if not defined PY (
  echo [ERROR] No usable Python 3 found.
  echo   The Microsoft Store python.exe alias is NOT a real Python.
  echo   Please install Python 3.10+ from python.org, or keep WorkBuddy's bundled Python.
  echo   If you still see this, run _CHECK-PY.bat and send its output.
  pause
  exit /b 1
)
echo        Python: %PY% %PYARG%

echo Installing dependencies for the full platform (8000) ...
"%PY%" %PYARG% -m pip install -r "%~dp0_SOURCE\deploy\requirements.txt"
echo.
echo Done. The standalone AI service needs no dependencies at all.
pause
