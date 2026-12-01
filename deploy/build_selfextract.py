# -*- coding: utf-8 -*-
r"""把交付 zip 做成一个自解压安装包 exe。

组员拿到 exe 双击：自动把文件释放到 %USERPROFILE%\StudyPlatformAI，
然后启动 START-HERE.bat（起 AI 服务 + 打开网页）。不用手动找解压入口。

依赖：Windows 自带 iexpress.exe（System32），无需第三方工具。
用法： python build_selfextract.py
产出： 桌面/学习平台-AI一键安装包.exe
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile

DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
SRC_ZIP = os.path.join(DESKTOP, "学习平台-AI交付包.zip")
OUT_EXE = os.path.join(DESKTOP, "学习平台-AI一键安装包.exe")
TMP_EXE = os.path.join(DESKTOP, "StudyPlatformAI-Setup.exe")

# 安装时执行的 bat：解压 payload.zip 到固定目录，再启动平台
INSTALL_BAT = """@echo off
chcp 65001 >nul
title Study Platform AI - Install
set "SRC=%~dp0"
set "DST=%USERPROFILE%\\StudyPlatformAI"
set "TMPX=%TEMP%\\aipkg_extract"
set "LOG=%TEMP%\\StudyPlatformAI-install.log"
>"%LOG%" echo [%date% %time%] install start
>>"%LOG%" echo SRC=%SRC%
>>"%LOG%" echo DST=%DST%
echo Installing Study Platform AI ...
echo Please wait, about 10 seconds.
if exist "%TMPX%" rd /s /q "%TMPX%" >>"%LOG%" 2>&1
md "%TMPX%" >>"%LOG%" 2>&1
echo [1/3] Extracting package ...
"%WINDIR%\\System32\\tar.exe" -xf "%SRC%payload.zip" -C "%TMPX%" >>"%LOG%" 2>&1
if errorlevel 1 goto FAIL
echo [2/3] Installing to %DST% ...
if not exist "%DST%" md "%DST%" >>"%LOG%" 2>&1
for /d %%D in ("%TMPX%\\*") do xcopy /E /Y /I /Q "%%D\\*" "%DST%\\" >>"%LOG%" 2>&1
if not exist "%DST%\\START-HERE.bat" goto FAIL
echo [3/3] Starting AI platform ...
start "" "%DST%\\START-HERE.bat"
echo.
echo   INSTALL OK
echo   Installed to: %DST%
echo   Log file: %LOG%
echo   Keep the black AI-Service window open while using AI.
timeout /t 20 >nul
exit /b 0
:FAIL
echo.
echo   INSTALL FAILED - details below
type "%LOG%"
echo   Log file: %LOG%
timeout /t 30 >nul
exit /b 1
"""

SED = """[Version]
Class=IEXPRESS
SEDVersion=3
[Options]
PackagePurpose=InstallApp
ShowInstallProgramWindow=1
HideExtractAnimation=1
UseLongFileName=1
InsideCompressed=0
CAB_FixedSize=0
CAB_ResvCodeSigning=0
RebootMode=N
InstallPrompt=%InstallPrompt%
DisplayLicense=%DisplayLicense%
FinishMessage=%FinishMessage%
TargetName=%TargetName%
FriendlyName=%FriendlyName%
AppLaunched=%AppLaunched%
PostInstallCmd=%PostInstallCmd%
AdminQuietInstCmd=%AdminQuietInstCmd%
UserQuietInstCmd=%UserQuietInstCmd%
SourceFiles=SourceFiles
[Strings]
InstallPrompt=
DisplayLicense=
FinishMessage=
TargetName={target}
FriendlyName=StudyPlatformAI Setup
AppLaunched=cmd /c install.bat
PostInstallCmd=<None>
AdminQuietInstCmd=
UserQuietInstCmd=
FILE0="payload.zip"
FILE1="install.bat"
[SourceFiles]
SourceFiles0={work}\\
[SourceFiles0]
%FILE0%=
%FILE1%=
"""


def main() -> None:
    if not os.path.exists(SRC_ZIP):
        raise SystemExit("[ERROR] 找不到交付包：" + SRC_ZIP)
    work = os.path.join(tempfile.gettempdir(), "aibuild_sfx")
    if os.path.isdir(work):
        shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)

    shutil.copyfile(SRC_ZIP, os.path.join(work, "payload.zip"))
    with open(os.path.join(work, "install.bat"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write(INSTALL_BAT)

    sed_path = os.path.join(work, "cfg.sed")
    with open(sed_path, "w", encoding="ascii") as f:
        f.write(SED.format(target=TMP_EXE, work=work))

    iexpress = os.path.join(os.environ["WINDIR"], "System32", "iexpress.exe")
    if os.path.exists(TMP_EXE):
        os.remove(TMP_EXE)
    r = subprocess.run([iexpress, "/N", sed_path], capture_output=True, text=True, timeout=180)
    if not os.path.exists(TMP_EXE):
        raise SystemExit("[ERROR] IExpress 未生成 exe：rc=%s err=%s" % (r.returncode, (r.stderr or "")[:300]))
    if os.path.exists(OUT_EXE):
        os.remove(OUT_EXE)
    shutil.move(TMP_EXE, OUT_EXE)
    print("[ok] self-extracting installer: " + OUT_EXE)
    print("[ok] size: %.1f MB" % (os.path.getsize(OUT_EXE) / 1024 / 1024))


if __name__ == "__main__":
    main()
