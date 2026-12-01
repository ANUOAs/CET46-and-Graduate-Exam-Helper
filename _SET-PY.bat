@echo off
rem ---------------------------------------------------------------------------
rem Find a working Python 3 interpreter and set PY / PYARG for the caller.
rem Validation uses the process exit code, so the Microsoft Store alias
rem (returncode 9009) is rejected even when it produces no output.
rem ---------------------------------------------------------------------------
set "PY="
set "PYARG="

rem 1) exact bundled Python on this machine
call :try "%USERPROFILE%\.workbuddy\binaries\python\versions\3.13.12\python.exe"

rem 2) any other bundled / installed Python (dir expands the wildcards)
for /f "usebackq delims=" %%P in (`dir /b /s "%USERPROFILE%\.workbuddy\binaries\python\versions\3*\python.exe" 2^>nul`) do call :try "%%P"
for /f "usebackq delims=" %%P in (`dir /b /s "%LOCALAPPDATA%\Programs\Python\python*.exe" 2^>nul`) do call :try "%%P"
for /f "usebackq delims=" %%P in (`dir /b /s "C:\Program Files\Python3*\python.exe" 2^>nul`) do call :try "%%P"
for /f "usebackq delims=" %%P in (`dir /b /s "C:\Program Files (x86)\Python3*\python.exe" 2^>nul`) do call :try "%%P"

rem 3) PATH lookup (WindowsApps alias fails validation automatically)
for /f "usebackq delims=" %%P in (`where python 2^>nul`) do call :try "%%~fP"
for /f "usebackq delims=" %%P in (`where py 2^>nul`) do call :try_arg "%%~fP" -3

goto :eof

:try
if defined PY goto :eof
set "LP_CAND=%~1"
"%LP_CAND%" -c "import sys;sys.exit(0 if sys.version_info[0]==3 else 1)" >nul 2>nul
if not errorlevel 1 set "PY=%LP_CAND%"
goto :eof

:try_arg
if defined PY goto :eof
set "LP_CAND=%~1"
set "LP_PYARG=%~2"
"%LP_CAND%" %LP_PYARG% -c "import sys;sys.exit(0 if sys.version_info[0]==3 else 1)" >nul 2>nul
if not errorlevel 1 (
  set "PY=%LP_CAND%"
  set "PYARG=%LP_PYARG%"
)
goto :eof
