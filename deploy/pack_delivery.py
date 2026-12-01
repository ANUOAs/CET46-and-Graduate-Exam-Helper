# -*- coding: utf-8 -*-
"""把 AI 学习平台打包成「一个 zip」，组员解压后双击即可用，且 AI 功能可用。

用法：  python pack_delivery.py
产出：  桌面/学习平台-AI交付包.zip

包内结构：
  学习平台-AI交付包/
    START-HERE.bat            启动 AI 服务(8020) + 打开单文件网页（默认入口）
    START-FULL-PLATFORM.bat   启动 AI + 完整平台(8000)，供前后端联调
    INSTALL-DEPS.bat          安装完整平台所需 Python 依赖（AI 服务本身零依赖）
    学习平台-双击打开.html     唯一桌面成品，打开即首页
    README-先看我.txt          中文使用说明
    _SOURCE/                   deploy / frontend / learning_platform 源码 + 方案文档
"""
from __future__ import annotations

import os
import shutil
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, ".."))
WORKSPACE = os.path.abspath(os.path.join(PROJ, "..", ".."))
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
OUT = os.path.join(DESKTOP, "学习平台-AI交付包.zip")
PKG = "学习平台-AI交付包"
SRC = "_SOURCE"

# ---------------------------------------------------------------------------
# 启动脚本全部用相对路径 + ASCII 字面量，换台电脑解压即可用
# ---------------------------------------------------------------------------
FIND_PY = r'''set "PY="
set "PYARG="
where python >nul 2>nul
if not errorlevel 1 set "PY=python"
if not defined PY (
  where py >nul 2>nul
  if not errorlevel 1 (
    set "PY=py"
    set "PYARG=-3"
  )
)
if not defined PY (
  for %%P in ("%LOCALAPPDATA%\Programs\Python\Python3*\python.exe") do if exist "%%~fP" set "PY=%%~fP"
)
if not defined PY (
  echo [ERROR] Python 3 not found. Install Python 3.10+ from python.org, then run this again.
  pause
  exit /b 1
)
'''

START_HERE = """@echo off
chcp 65001 >nul
title Study Platform AI - One Click
cd /d "%~dp0"

rem ---- AI service uses only Python standard library; no pip install needed ----
set "DEPLOY=%~dp0{SRC}\\deploy"
if not exist "%DEPLOY%\\ai_service.py" (
  echo [ERROR] Source folder missing: %DEPLOY%
  pause
  exit /b 1
)
{FIND_PY}
set "AI_SERVICE_TOKEN=demo-token"
set "AI_SERVICE_PORT=8020"

echo [1/2] Checking AI service on 127.0.0.1:8020 ...
netstat -ano | findstr /C:"127.0.0.1:8020" | findstr /C:"LISTENING" >nul
if errorlevel 1 (
  echo        Starting AI service ^(real SQLite + DeepSeek^) ...
  start "AI-Service-8020" /D "%DEPLOY%" "%PY%" %PYARG% ai_service.py
  timeout /t 6 >nul
  netstat -ano | findstr /C:"127.0.0.1:8020" | findstr /C:"LISTENING" >nul
  if errorlevel 1 echo [WARN] AI service did not start. Check Python 3 and the black window.
) else (
  echo        Already running.
)

rem ---- Web page filename is matched by wildcard: no non-ASCII path literal in this bat ----
set "PAGE="
for %%F in ("%~dp0*.html") do set "PAGE=%%~fF"
if not defined PAGE (
  echo [ERROR] No web page found next to this bat.
  pause
  exit /b 1
)
echo [2/2] Opening web page ...
start "" "%PAGE%"

echo.
echo   Page  : %PAGE%
echo   AI    : http://127.0.0.1:8020  ^(real SQLite + DeepSeek^)
echo   Login : automatic student demo account, opens the HOME page.
echo   Study Plan -^> AI wizard / Study Report; AI Assistant -^> QA / Homework Grading.
echo.
echo   Keep the black "AI-Service-8020" window open while using the page.
echo   This window can be closed now.
echo.
pause
""".replace("{SRC}", SRC).replace("{FIND_PY}", FIND_PY)

START_FULL = """@echo off
chcp 65001 >nul
title Study Platform - Full Stack + AI
cd /d "%~dp0"

set "DEPLOY=%~dp0{SRC}\\deploy"
if not exist "%DEPLOY%\\ai_service.py" (
  echo [ERROR] Source folder missing: %DEPLOY%
  pause
  exit /b 1
)
{FIND_PY}
set "AI_SERVICE_TOKEN=demo-token"
set "AI_SERVICE_PORT=8020"

echo [1/3] AI service ...
netstat -ano | findstr /C:"127.0.0.1:8020" | findstr /C:"LISTENING" >nul
if errorlevel 1 start "AI-Service-8020" /D "%DEPLOY%" "%PY%" %PYARG% ai_service.py

echo [2/3] Platform backend on 127.0.0.1:8000 ...
netstat -ano | findstr /C:"127.0.0.1:8000" | findstr /C:"LISTENING" >nul
if errorlevel 1 start "Backend-8000" /D "%DEPLOY%" "%PY%" %PYARG% -m uvicorn app.main:app --host 127.0.0.1 --port 8000

timeout /t 7 >nul
echo [3/3] Opening platform ...
start "" "http://127.0.0.1:8000/?autologin=1#/"

echo.
echo   Platform : http://127.0.0.1:8000/?autologin=1#/
echo   Manual   : http://127.0.0.1:8000/   student / student123
echo   Swagger  : http://127.0.0.1:8000/docs
echo   AI Lab   : http://127.0.0.1:8020/?token=demo-token
echo.
echo   If backend 8000 fails, run INSTALL-DEPS.bat first (needs internet once).
echo   Close the black windows to stop the servers.
echo.
pause
""".replace("{SRC}", SRC).replace("{FIND_PY}", FIND_PY)

INSTALL_DEPS = """@echo off
chcp 65001 >nul
title Install Python Dependencies
cd /d "%~dp0"
{FIND_PY}
echo Installing dependencies for the full platform (8000) ...
"%PY%" %PYARG% -m pip install -r "%~dp0{SRC}\\deploy\\requirements.txt"
echo.
echo Done. The standalone AI service needs no dependencies at all.
pause
""".replace("{SRC}", SRC).replace("{FIND_PY}", FIND_PY)

README = """学习平台 · AI 模块交付包（给组员）
============================================================

【最快开始】
1. 把整个 zip 解压到任意目录（建议纯英文路径，例如 D:\\study-ai）。
2. 双击 START-HERE.bat。
   它会自动启动 AI 服务（127.0.0.1:8020）并打开网页，打开即是首页，
   已自动登录演示学生账号。AI 功能直接可用（真实 SQLite + DeepSeek）。
3. 使用时保持黑色 "AI-Service-8020" 窗口开着；关掉它 AI 就断开。

【页面里能试什么】
- 学习计划：首次进入会弹 AI 定制向导（考研/四级/六级 → 专业/板块 → 详细问卷）；
  已有「我的学习计划」沿用页面原本功能。
- 每日任务：按计划表日期自然推进；新的一天如有未完成任务，会询问「顺延到今天 /
  重新分配到剩余计划 / 保持原样」。首页有提示，右下角「📅 AI 计划表」不用打字，
  直接从「当前目标板块 / 课程 / 章节 / 课时 / 学习模块」里选想学的内容，系统带出
  建议量并直接跳到对应课程；可换日期、勾选完成、新增/删除任务、一键恢复 AI 原版。
  目录按用户在向导里选的考试目标 / 专业 / 板块动态生成（考研选数据结构时只出
  数据结构知识点与 408 课程，不会再全是四级课），顶部显示当前目标并可手动切换。
  课程目录来自网页真实的 10 门课（deploy/course_catalog.json），课程 id 与
  #/course/:id 一致；跳转地址由服务端按课程 id 生成，用户或模型都不能手写 URL。
  同一天里每项内容只能安排一次：当天已选过的选项会置灰标「当天已安排」，
  换日期造成冲突会阻止并提示；保存时再兜底合并，本地库只按行写一次不会翻倍。
  打开页面会自动清理旧版留下的重复任务（含多次采纳残留的旧 AI 计划），
  计划表里也有「🧹 合并重复」按钮；服务端 /ai/plan/dedupe 同步清理 SQLite。
- AI 助手：分「智能答疑」和「作业批改」；作业帮式上传入口是框架，
  「提交代码」已接通真 AI 评分。
- 学习计划页 → 学习报告：点「立即生成报告」→ 周/月切换 → 生成后询问是否保存；
  每份报告独立留存，可查看、可删除（二次确认），新报告不会覆盖旧报告。

【给前后端同学继续开发】
- 源码全在 _SOURCE/ 目录：
    _SOURCE/deploy           FastAPI 后端 + AI 服务 + 已构建网页 + 演示数据库
    _SOURCE/frontend         Vue 前端源码（npm install && npm run dev）
    _SOURCE/learning_platform  Python 后端项目源码
- 跑完整平台联调：先双击 INSTALL-DEPS.bat（只需联网装一次依赖），
  再双击 START-FULL-PLATFORM.bat，浏览器打开 http://127.0.0.1:8000/?autologin=1#/
  手动登录账号：student / student123；接口文档：http://127.0.0.1:8000/docs
  AI 试验台：http://127.0.0.1:8020/?token=demo-token
- 后端接 AI 的关键说明在 _SOURCE/deploy/AI模块接入说明.md；
  设计方案在 _SOURCE/AI学习助手-个性化设计方案.md。
- 重要约定：所有客观数值（时长、进度、完成率、薄弱点）由真实 SQL 聚合，
  AI 只生成建议、不改数值；学生可自己选择采纳/部分采纳/保留原计划。

【环境要求与注意】
- AI 服务只用 Python 标准库，机器上有 Python 3.10+ 即可，不需要 pip install。
  若 START-HERE.bat 提示找不到 Python，请先安装 Python 并勾选 Add to PATH。
- _SOURCE/deploy/ai_llm.env 内含真实 DeepSeek API Key，用来保证你打开就能用。
  请勿把本包公开发布或上传到公共仓库；要换自己的密钥直接改这个文件。
- _SOURCE/deploy/learning_platform.db 是演示数据库，AI 数值全部从这里算出来。
  需要复原演示数据：cd _SOURCE/deploy 后执行 python seed_ai_data.py --reset --all。
- 「保存的学习报告」存在浏览器 localStorage，换电脑/换浏览器不会跟着走。
"""


def ignored(_dir, names):
    skip = {"__pycache__", ".venv", "node_modules", ".git", ".pytest_cache"}
    return set(n for n in names if n in skip or n.endswith(".pyc"))


def main() -> None:
    tmp = tempfile.mkdtemp(prefix="study-ai-pack-")
    root = os.path.join(tmp, PKG)
    os.makedirs(root)
    source = os.path.join(root, SRC)
    os.makedirs(source)

    # 网页成品
    page = os.path.join(DESKTOP, "学习平台-双击打开.html")
    if not os.path.exists(page):
        page = os.path.join(PROJ, "学习平台-AI助手(双击打开)-工程备份.html")
    shutil.copyfile(page, os.path.join(root, "学习平台-双击打开.html"))

    # 源码（排除缓存和本机虚拟环境，避免把个人机器路径带过去）
    for name in ("deploy", "frontend", "learning_platform"):
        shutil.copytree(os.path.join(PROJ, name), os.path.join(source, name), ignore=ignored)
    for name in ("AI学习助手-个性化设计方案.md", "基于Python的AI实践问题.txt"):
        p = os.path.join(WORKSPACE if name.startswith("AI") else PROJ, name)
        if os.path.exists(p):
            shutil.copyfile(p, os.path.join(source, name))

    # bat 用 ASCII 内容 + UTF-8，避免中文路径字面量在 cmd 里乱码
    for name, text in (("START-HERE.bat", START_HERE),
                       ("START-FULL-PLATFORM.bat", START_FULL),
                       ("INSTALL-DEPS.bat", INSTALL_DEPS)):
        with open(os.path.join(root, name), "w", encoding="utf-8", newline="\r\n") as f:
            f.write(text)
    with open(os.path.join(root, "README-先看我.txt"), "w", encoding="utf-8-sig") as f:
        f.write(README)

    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for cur, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in ignored("", [d])]
            for fn in files:
                full = os.path.join(cur, fn)
                z.write(full, os.path.relpath(full, tmp))
    shutil.rmtree(tmp, ignore_errors=True)
    print("[ok] delivery zip: " + OUT)
    print("[ok] size: %.1f MB" % (os.path.getsize(OUT) / 1024 / 1024))


if __name__ == "__main__":
    main()
