@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"
echo Generating database report...

set "PY="
for /d %%D in ("%~dp0..\*") do (
  if not defined PY if exist "%%~D\backend\.venv\Scripts\python.exe" (
    "%%~D\backend\.venv\Scripts\python.exe" -c "import sqlite3" >nul 2>nul
    if not errorlevel 1 set "PY=%%~D\backend\.venv\Scripts\python.exe"
  )
)
if not defined PY set "PY=python"

"!PY!" "%~dp0view_db.py"
if errorlevel 1 (
  echo [ERROR] Could not generate report.
  pause
  exit /b 1
)
start "" "%~dp0db_view.html"
echo Done. Opening report in browser...
timeout /t 2 >nul
