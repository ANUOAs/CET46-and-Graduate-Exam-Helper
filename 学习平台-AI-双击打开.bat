@echo off
chcp 65001 >nul
title Study Platform AI - One Click
setlocal

rem ---- Locate the project (no non-ASCII path literals in this file) ----
set "ROOT=C:\Users\34479\WorkBuddy\2026-11-24-17-59-57"
set "DEPLOY="
for /d %%A in ("%ROOT%\*") do (
  for /d %%B in ("%%A\*") do (
    if exist "%%B\deploy\ai_service.py" set "DEPLOY=%%B\deploy"
  )
)
if not defined DEPLOY (
  echo [ERROR] Cannot find deploy\ai_service.py under:
  echo   %ROOT%
  pause
  exit /b 1
)

set "PY=python"
where python >nul 2>nul
if errorlevel 1 (
  if exist "C:\Users\34479\AppData\Local\Programs\Python\Python311\python.exe" (
    set "PY=C:\Users\34479\AppData\Local\Programs\Python\Python311\python.exe"
  ) else (
    echo [ERROR] Python not found. Install Python 3.10+ or keep the bundled .venv.
    pause
    exit /b 1
  )
)

set "AI_SERVICE_TOKEN=demo-token"
set "AI_SERVICE_PORT=8001"

rem ---- Start AI service only if port 8001 is free ----
netstat -ano | findstr /C:"127.0.0.1:8001" | findstr /C:"LISTENING" >nul
if errorlevel 1 (
  echo [1/2] Starting AI service on 127.0.0.1:8001 ...
  start "AI-Service-8001" /D "%DEPLOY%" "%PY%" ai_service.py
  timeout /t 5 >nul
) else (
  echo [1/2] AI service already running on port 8001.
)

rem ---- Open the single AI web page next to this bat (no CJK path literals) ----
rem Desktop keeps exactly one html: 学习平台-双击打开.html, so scan any *.html here.
set "PAGE="
for %%F in ("%~dp0*.html") do if not defined PAGE set "PAGE=%%~fF"
if not defined PAGE (
  echo [ERROR] Cannot find the AI web page next to this bat.
  pause
  exit /b 1
)
echo [2/2] Opening the platform web page ...
start "" "%PAGE%"

echo.
echo   Page    : %PAGE%
echo   AI      : http://127.0.0.1:8001   (real SQLite database + DeepSeek)
echo   Login   : automatic (student demo account)
echo   Route   : opens at the HOME page. Click "Study Plan" for the AI setup wizard.
echo.
echo   Keep the black "AI-Service-8001" window open while using the page.
echo   Close that window to stop AI. This window can be closed now.
echo.
pause
