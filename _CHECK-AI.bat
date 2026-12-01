@echo off
chcp 65001 >nul
title Check AI Service (8020)
call "%~dp0_SET-PY.bat"
if not defined PY (
  echo [FAIL] No usable Python 3. Run _CHECK-PY.bat for details.
  pause
  exit /b 1
)
"%PY%" %PYARG% "%~dp0_check_ai.py"
echo.
pause
