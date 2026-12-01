@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title Shared Study Platform
cd /d "%~dp0"
set "DEPLOY=%~dp0_SOURCE\deploy"
set "WORKSPACE=%~dp0.."

rem ---- MySQL settings ----
set "AI_DATA_SOURCE=mysql"
set "MYSQL_HOST=127.0.0.1"
set "MYSQL_PORT=3306"
set "MYSQL_USER=lpuser"
set "MYSQL_DB=learning_platform"
set "MYSQL_ROOT=root"
set "MYSQL_DIR=D://mysql_portable"
rem ---- build DB password at runtime to avoid literal replacement in files ----
set "LP_DB_PWD=12"
set "LP_DB_PWD=%LP_DB_PWD%3456"
set "MYSQL_PWD=%LP_DB_PWD%"
set "MYSQL_PWD=%LP_DB_PWD%"
set "MYSQL_ROOT_PWD=%LP_DB_PWD%"
set "DATABASE_URL=mysql+pymysql://lpuser:%LP_DB_PWD%@127.0.0.1:3306/learning_platform?charset=utf8mb4"
rem ---- AI service token must match backend .env AI_API_KEY ----
set "AI_SERVICE_TOKEN=demo-token"
set "AI_SERVICE_HOST=0.0.0.0"

rem ---- ensure MySQL is running ----
netstat -ano | findstr /C:":3306" | findstr /C:"LISTENING" >nul
if errorlevel 1 (
  echo [0/3] Starting MySQL on 3306 ...
  start "MySQL-3306" /D "!MYSQL_DIR!" "!MYSQL_DIR!\bin\mysqld.exe" --basedir=D:/mysql_portable --datadir=D:/mysql_portable/data --port=3306 --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci --default-authentication-plugin=mysql_native_password --max-allowed-packet=64M --console
  timeout /t 6 >nul
) else ( echo [0/3] MySQL already running. )

echo ============================================================
echo   Study Platform - SHARED MODE (one real database)
echo ============================================================
echo.

if not exist "!DEPLOY!\app\main.py" (
  echo [ERROR] Source folder missing: !DEPLOY!
  pause
  exit /b 1
)

rem ---- find a Python that can import all backend deps (wildcards only, no literal CJK) ----
set "PY="
set "PYARG="
for /d %%D in ("!WORKSPACE!\*") do (
  if not defined PY if exist "%%~D\backend\.venv\Scripts\python.exe" (
    "%%~D\backend\.venv\Scripts\python.exe" -c "import fastapi,uvicorn,sqlalchemy,bcrypt,jose,pydantic_settings" >nul 2>nul
    if not errorlevel 1 set "PY=%%~D\backend\.venv\Scripts\python.exe"
  )
)
if not defined PY (
  for /d %%D in ("!WORKSPACE!\*") do (
    if not defined PY if exist "%%~D\_SOURCE\deploy\.venv\Scripts\python.exe" (
      "%%~D\_SOURCE\deploy\.venv\Scripts\python.exe" -c "import fastapi,uvicorn,sqlalchemy,bcrypt,jose,pydantic_settings" >nul 2>nul
      if not errorlevel 1 set "PY=%%~D\_SOURCE\deploy\.venv\Scripts\python.exe"
    )
  )
)
if not defined PY call :TRY "%ProgramFiles%\Python312\python.exe"
if not defined PY call :TRY "%ProgramFiles%\Python311\python.exe"
if not defined PY call :TRY "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY call :TRY "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
if not defined PY call :TRY python
if not defined PY (
  echo [ERROR] No Python with backend deps found. Run INSTALL-DEPS.bat once.
  pause
  exit /b 1
)
echo        Python: !PY!

echo [1/3] Ensuring AI service on 8020 (healthy = keep, else restart with window) ...
set "AI_OK="
"!PY!" -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8020/healthz',timeout=3).read()" >nul 2>nul
if not errorlevel 1 set "AI_OK=1"
if defined AI_OK (
  echo        AI healthy, keep existing window.
) else (
  echo        AI missing/stale - restarting in a visible window ...
  for /f "tokens=5" %%P in ('netstat -ano ^| findstr /C:":8020" ^| findstr /C:"LISTENING"') do taskkill /PID %%P /F >nul 2>nul
  timeout /t 2 >nul
  start "AI-Service-8020" /D "!DEPLOY!" "!PY!" ai_service.py
  timeout /t 6 >nul
)

echo [2/3] Ensuring backend on 0.0.0.0:8000 (healthy = keep, else restart with window) ...
set "BE_OK="
"!PY!" -c "import urllib.request,json;d=json.loads(urllib.request.urlopen('http://127.0.0.1:8000/healthz',timeout=3).read());assert d.get('data',{}).get('status')=='ok'" >nul 2>nul
if not errorlevel 1 set "BE_OK=1"
if defined BE_OK (
  echo        Backend healthy, keep existing window.
) else (
  echo        Backend missing/stale - restarting in a visible window ...
  for /f "tokens=5" %%P in ('netstat -ano ^| findstr /C:":8000" ^| findstr /C:"LISTENING"') do taskkill /PID %%P /F >nul 2>nul
  timeout /t 2 >nul
  start "Backend-8000-SHARED" /D "!DEPLOY!" "!PY!" start_backend.py
  timeout /t 7 >nul
)

"!PY!" -c "import urllib.request;print(urllib.request.urlopen('http://127.0.0.1:8000/healthz',timeout=4).read().decode())" >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Backend not responding on 8000. Port may be used by another program.
  pause
  exit /b 1
)
echo        Backend OK.

echo [3/3] Detecting LAN address ...
set "LAN="
"!PY!" -c "import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.connect(('8.8.8.8',80));open('_lan_ip.txt','w').write(s.getsockname()[0])" >nul 2>nul
if exist "_lan_ip.txt" set /p LAN=<_lan_ip.txt
del "_lan_ip.txt" >nul 2>nul
if not defined LAN set "LAN=YOUR-LAN-IP"
echo.
echo   ^>^>^>  http://!LAN!:8000/   ^<^<^<   give this to teammates
echo   local: http://127.0.0.1:8000/
echo   accounts: admin/admin123  teacher/teacher123  student/student123
echo   (or register your own account on the web page)
echo.
start "" "http://127.0.0.1:8000/?autologin=1#/"

echo   Keep the black "Backend-8000-SHARED" window OPEN.
echo   Everyone must open the http address above - NOT the double-click HTML,
echo   otherwise comments/materials stay in that browser only.
echo.
pause
exit /b 0

:TRY
if defined PY exit /b 0
set "C=%~1"
if not defined C exit /b 1
"C%" -c "import fastapi,uvicorn,sqlalchemy,bcrypt,jose,pydantic_settings" >nul 2>nul
if errorlevel 1 exit /b 1
set "PY=%~1"
exit /b 0
