#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""学研课堂 · AI 服务（独立进程 / 标准库实现 / 零第三方依赖）

作用：把 ai_engine.py 的能力以 HTTP 暴露出来，且【完全对齐】现有后端
      deploy/app/routers/ai.py 中 call_ai() 的对接契约：

  后端会 POST  { "messages": [{"role":...}, ...] }
  到           AI_API_BASE_URL
  头部带       Authorization: Bearer ${AI_API_KEY}
  并取返回值   result["content"] 或 result["answer"]

  因此本服务的 POST /ai/chat 直接返回顶层 {"content": "...", "answer": "..."}，
  后端一行代码都不用改，只要在 deploy/.env 里填：
      AI_API_BASE_URL=http://127.0.0.1:8020/ai/chat
      AI_API_KEY=<你自定义的令牌>
  并在本服务侧设同样的 AI_SERVICE_TOKEN=<你自定义的令牌>。

【预留位 ①】真实大模型：环境变量 AI_LLM_BASE_URL / AI_LLM_API_KEY / AI_LLM_MODEL。
             不填则全程规则兜底，功能可用、数据真实落库，只是文案非模型生成。
【预留位 ②】用户身份：现有 call_ai() 不传 user_id。本服务支持从 body.user_id /
             查询参数 / X-User-Id 头读取；若都没有，退回 AI_DEFAULT_USER_ID（默认 3，
             即工程里的 student 账号），并在响应 _meta.identity_source 标注
             "default(需后端补传 user_id)"。后端补 2 行即可变成按人取数（见接入说明）。
【预留位 ③】数据源：AI_DB_PATH 指向真实 learning_platform.db；AI_DATA_SOURCE=http 时
             走 ai_engine.HttpStore 预留位（默认 sqlite，不影响当前运行）。
【预留位 ④】路由：以下 run_* 入口也可由后端同学直接挂进自己的 FastAPI 路由，
             这样就不需要单独起本进程。

运行：  python ai_service.py            默认 127.0.0.1:8020
       AI_SERVICE_PORT=9000 python ai_service.py
浏览器：启动后打开 http://127.0.0.1:8020/  → 内置「AI 试验台」网页
        （四个模块可直接点，数据来自真实 SQLite；页面文件 ai_console.html）
        若设置了 AI_SERVICE_TOKEN，网页地址加 ?token=<令牌> 即可，例如
        http://127.0.0.1:8020/?token=demo-token
自测：  python ai_engine.py（同目录 app/services/ 下）
"""
from __future__ import annotations

import json
import os
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

_DEPLOY = os.path.dirname(os.path.abspath(__file__))
if _DEPLOY not in sys.path:
    sys.path.insert(0, _DEPLOY)

try:
    from app.services import ai_engine as E
except Exception:  # 允许脱离包结构单独运行
    import importlib.util
    _spec = importlib.util.spec_from_file_location(
        "ai_engine", os.path.join(_DEPLOY, "app", "services", "ai_engine.py"))
    E = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(E)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HOST = os.getenv("AI_SERVICE_HOST", "127.0.0.1")
PORT = int(os.getenv("AI_SERVICE_PORT", "8020"))
SERVICE_TOKEN = os.getenv("AI_SERVICE_TOKEN", "")  # 与后端 .env 的 AI_API_KEY 保持一致
DEFAULT_USER_ID = int(os.getenv("AI_DEFAULT_USER_ID", "3"))

STORE = E.get_store()  # 启动时即连真实库并 CREATE TABLE IF NOT EXISTS

# 网页弹窗保存的「会话档位」：key 是 user_id。
# 后端 call_ai() 只转发 messages，不带 model/style，所以这里按用户记住弹窗选择，
# 让平台 8000 的智能答疑/报告/批改也跟着用同一个模型与风格。
RUNTIME_OPTIONS: dict[int, dict] = {}


VALID_STYLES = ("", "auto", "详细拆解", "简洁速答", "深度拓展")


def runtime(uid: int, body: dict) -> tuple[str | None, str | None]:
    saved = RUNTIME_OPTIONS.get(uid, {})
    model = body.get("model") or saved.get("model")
    style = body.get("style") or saved.get("style")
    if model not in E.AVAILABLE_MODELS:
        model = None
    if style not in VALID_STYLES:
        style = None
    return model, style


def meta(identity_source: str, model: str | None = None) -> dict:
    fallback = E.AI_LLM_MODEL if E.AI_LLM_API_KEY else "rule-based-fallback"
    return {
        "prompt_version": E.PROMPT_VERSION,
        "model": model or fallback,
        "available_models": list(E.AVAILABLE_MODELS),
        "db": STORE.path,
        "identity_source": identity_source,
        "data_from_real_db": True,
    }


def pick_user(body: dict, query: dict, headers) -> tuple[int, str]:
    raw = (body.get("user_id") or (query.get("user_id") or [None])[0]
           or headers.get("X-User-Id"))
    if raw not in (None, "", 0):
        try:
            return int(raw), "request(按用户取数)"
        except (TypeError, ValueError):
            pass
    return DEFAULT_USER_ID, "default(需后端补传 user_id)"


class Handler(BaseHTTPRequestHandler):
    server_version = "XueyanAI/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[ai] %s - %s\n" % (self.address_string(), fmt % args))

    # ------------------------------------------------------------------ 基础
    def _send(self, obj, status: int = 200):
        payload = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type,Authorization,X-User-Id")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.end_headers()
        self.wfile.write(payload)

    def _send_html(self, html: str, status: int = 200):
        payload = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def _serve_console(self):
        """内置试验台网页：不依赖 Vue 构建，双击 bat 后浏览器直接可点。"""
        path = os.path.join(_DEPLOY, "ai_console.html")
        try:
            with open(path, "r", encoding="utf-8") as f:
                return self._send_html(f.read())
        except OSError:
            return self._send_html(
                "<meta charset='utf-8'><h3>缺少 ai_console.html</h3>"
                "<p>请把 ai_console.html 放在与 ai_service.py 同一目录，"
                "或直接用 <a href='/healthz'>/healthz</a> 与 /ai/* 端点调试。</p>", 404)

    def _body(self) -> dict:
        n = int(self.headers.get("Content-Length", "0") or 0)
        if not n:
            return {}
        try:
            return json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception:
            return {}

    def _auth_ok(self) -> bool:
        if not SERVICE_TOKEN:
            return True
        # 试验台网页与健康检查是本地只读入口，浏览器不带令牌也应能打开
        p = urlparse(self.path).path.rstrip("/") or "/"
        if self.command == "GET" and p in ("/", "/demo", "/console", "/healthz"):
            return True
        given = self.headers.get("Authorization", "").replace("Bearer", "").strip()
        return given == SERVICE_TOKEN

    def do_OPTIONS(self):
        self._send({}, 204)

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    # ------------------------------------------------------------------ 路由
    def _dispatch(self, method: str):
        u = urlparse(self.path)
        path, query = u.path.rstrip("/") or "/", parse_qs(u.query)

        # 内置网页试验台：GET / 或 /demo（放在鉴权之前，浏览器可直接打开）
        if method == "GET" and path in ("/", "/demo", "/console"):
            return self._serve_console()

        body = self._body() if method == "POST" else {}
        uid, identity = pick_user(body, query, self.headers)

        if not self._auth_ok():
            return self._send({"code": 1, "message": "AI_SERVICE_TOKEN 校验失败"}, 401)

        try:
            if path == "/healthz":
                return self._send({"code": 0, "data": {
                    "status": "ok", "tables": STORE.tables(),
                    "ai_tables": [t for t in STORE.tables() if t.startswith("ai_")],
                    **meta(identity)}})

            if path == "/ai/schema":
                return self._send({"code": 0, "data": {
                    "tables": STORE.tables(), "ddl": E.AI_SCHEMA,
                    **meta(identity)}})

            # ---- 网页弹窗保存会话档位（模型 / 答疑风格）
            if path == "/ai/options" and method == "POST":
                raw_model = body.get("model")
                raw_style = body.get("style")
                chosen_model = raw_model if raw_model in E.AVAILABLE_MODELS else None
                chosen_style = raw_style if raw_style in VALID_STYLES else None
                RUNTIME_OPTIONS[uid] = {
                    "model": chosen_model,
                    "style": chosen_style if chosen_style not in ("", "auto") else None}
                # 答疑风格同时写进 AI 偏好表，让画像/报告也按用户意愿走
                if chosen_style:
                    E.save_prefs(STORE, uid, {
                        "answer_style": "auto" if chosen_style == "auto" else chosen_style})
                return self._send({"code": 0, "data": {
                    "user_id": uid, "options": RUNTIME_OPTIONS[uid],
                    "prefs": E.get_prefs(STORE, uid), **meta(identity, chosen_model)}})

            # ---- 智能答疑：严格对齐 call_ai() 契约
            if path == "/ai/chat" and method == "POST":
                messages = body.get("messages") or []
                if not messages and body.get("content"):
                    messages = [{"role": "user", "content": body["content"]}]
                model, style = runtime(uid, body)
                result = E.run_chat(STORE, uid, messages,
                                    course_id=body.get("course_id"),
                                    style=style, model=model)
                result["model"] = meta(identity, model)["model"]
                text = E.render_chat_text(result)
                # content / answer 都在顶层，兼容后端 result.get("content") or get("answer")
                return self._send({"content": text, "answer": text,
                                   "code": 0, "message": "success",
                                   "data": result, "_meta": meta(identity, model)})

            # ---- 学习路径推荐：先收用户意愿，再由真实数据生成
            #      preview=1 时只返回预览、不写学习计划表（首次进入弹窗用）
            if path == "/ai/plan/generate" and method == "POST":
                model, _ = runtime(uid, body)
                preview = bool(body.get("preview"))
                data = E.run_plan_generate(STORE, uid, body, body.get("course_id"),
                                           model=model, persist=not preview)
                return self._send({"code": 0, "message": "success", "data": data,
                                   "_meta": meta(identity, model)})

            # ---- 首次弹窗裁决：这一步才落库（采纳 / 保留 / 部分采纳）
            if path == "/ai/plan/onboard/decide" and method == "POST":
                data = E.run_onboard_decide(
                    STORE, uid, body.get("plan") or {},
                    body.get("decision") or "rejected",
                    body.get("accepted_indexes") or [],
                    body.get("reject_reason") or "")
                return self._send({"code": 0, "message": "success", "data": data,
                                   "_meta": meta(identity)})

            # ---- 计划表可选项：按用户当前考试目标 / 板块，从网页真实课程目录里挑
            if path == "/ai/plan/options" and method == "GET":
                constraints = {
                    "goal": (query.get("goal") or [""])[0],
                    "major": (query.get("major") or [""])[0],
                    "subjects": (query.get("subjects") or [""])[0],
                    "hints": (query.get("hints") or [""])[0][:600],
                    "manual": (query.get("manual") or [""])[0] == "1",
                }
                return self._send({"code": 0, "message": "success",
                                   "data": E.plan_options(STORE, uid, constraints),
                                   "_meta": meta(identity)})

            # ---- AI 计划表：展示完整计划 + 用户选择式编辑 + 跨天滚动
            if path == "/ai/plan/table":
                raw_pid = (body.get("plan_id") if method == "POST"
                           else (query.get("plan_id") or [None])[0])
                pid = int(raw_pid) if raw_pid else None
                if not pid:
                    pid = (E.get_plan_table(STORE, uid) or {}).get("plan_id")
                if not pid:
                    return self._send({"code": 1, "message": "该用户暂无 active 计划"}, 400)
                if method == "GET":
                    data = E.get_plan_table(STORE, uid, pid)
                else:
                    data = E.update_plan_table(
                        STORE, uid, pid, body.get("tasks") or [],
                        body.get("deleted_ids") or [])
                return self._send({"code": 0, "message": "success", "data": data,
                                   "_meta": meta(identity)})

            # ---- 一次性数据修复：合并旧版保存 bug 留下的重复任务
            if path == "/ai/plan/dedupe" and method == "POST":
                raw_pid = body.get("plan_id")
                pid = int(raw_pid) if raw_pid else None
                if not pid:
                    pid = (E.get_plan_table(STORE, uid) or {}).get("plan_id")
                data = (E.dedupe_plan_tasks(STORE, uid, pid) if pid
                        else {"plan_id": None, "removed": 0, "removed_ids": []})
                return self._send({"code": 0, "message": "success", "data": data,
                                   "_meta": meta(identity)})

            if path == "/ai/plan/rollover" and method == "POST":
                raw_pid = body.get("plan_id")
                pid = int(raw_pid) if raw_pid else None
                if not pid:
                    pid = (E.get_plan_table(STORE, uid) or {}).get("plan_id")
                if not pid:
                    return self._send({"code": 1, "message": "该用户暂无 active 计划"}, 400)
                data = E.rollover_plan_tasks(
                    STORE, uid, pid, body.get("task_ids") or [],
                    body.get("strategy") or "keep")
                return self._send({"code": 0, "message": "success", "data": data,
                                   "_meta": meta(identity)})

            # ---- 规则触发诊断：只生成 pending 建议，不改动原计划
            if path == "/ai/plan/diagnose" and method == "POST":
                plan_id = int(body.get("plan_id") or 0)
                if not plan_id:
                    row = STORE.one("SELECT id FROM study_plans WHERE user_id=? "
                                    "AND status='active' ORDER BY id DESC LIMIT 1", (uid,))
                    plan_id = row["id"] if row else 0
                if not plan_id:
                    return self._send({"code": 1, "message": "该用户暂无 active 计划"}, 400)
                model, _ = runtime(uid, body)
                data = E.run_diagnose(STORE, uid, plan_id, model=model)
                return self._send({"code": 0, "message": "success", "data": data,
                                   "_meta": meta(identity)})

            # ---- 用户裁决：采纳 / 保留原计划 / 部分采纳
            if path == "/ai/plan/decide" and method == "POST":
                data = E.run_decide(STORE, uid, int(body.get("revision_id") or 0),
                                    body.get("decision") or "rejected",
                                    body.get("accepted_indexes") or [],
                                    body.get("reject_reason") or "")
                return self._send({"code": 0, "message": "success", "data": data,
                                   "_meta": meta(identity)})

            if path == "/ai/plan/revisions" and method == "GET":
                rows = STORE.query(
                    "SELECT id,plan_id,version_no,trigger_type,decision,created_at,expires_at "
                    "FROM ai_plan_revision WHERE user_id=? ORDER BY id DESC", (uid,))
                return self._send({"code": 0, "data": rows, "_meta": meta(identity)})

            # ---- 作业自动批改
            if path == "/ai/homework/grade" and method == "POST":
                model, _ = runtime(uid, body)
                data = E.run_grade(STORE, uid, body, model=model)
                return self._send({"code": 0, "message": "success", "data": data,
                                   "_meta": meta(identity)})

            # ---- 学习报告（周 / 月）
            if path == "/ai/report" and method == "GET":
                period = (query.get("period") or ["week"])[0]
                model, _ = runtime(uid, {})
                data = E.run_report(STORE, uid,
                                    period if period in ("week", "month") else "week",
                                    model=model)
                return self._send({"code": 0, "message": "success", "data": data,
                                   "_meta": meta(identity)})

            # ---- 偏好档位（答疑风格 / 计划模式 / 反馈侧重 …）
            if path == "/ai/prefs" and method == "GET":
                return self._send({"code": 0, "data": E.run_prefs(STORE, uid),
                                   "_meta": meta(identity)})
            if path == "/ai/prefs" and method == "POST":
                return self._send({"code": 0, "data": E.run_prefs(STORE, uid, body),
                                   "_meta": meta(identity)})

            # 聊天路径出错时也必须给可显示的文本，避免前端白屏
            if path == "/ai/chat":
                return self._send({"content": "（AI 服务路径不正确，请检查 AI_API_BASE_URL）",
                                   "answer": "（AI 服务路径不正确）", "code": 1}, 404)
            return self._send({"code": 1, "message": f"未知端点 {method} {path}"}, 404)

        except Exception as exc:
            traceback.print_exc()
            msg = f"AI 服务异常：{exc}"
            if path == "/ai/chat":
                return self._send({"content": f"（AI 服务暂时不可用：{exc}）",
                                   "answer": f"（AI 服务暂时不可用：{exc}）",
                                   "code": 1, "message": msg}, 200)
            return self._send({"code": 1, "message": msg, "data": None}, 500)


def main():
    print("=" * 72)
    print("学研课堂 · AI 服务已启动")
    print(f"  地址          http://{HOST}:{PORT}")
    print(f"  网页试验台    http://{HOST}:{PORT}/" +
          ("?token=" + SERVICE_TOKEN if SERVICE_TOKEN else "") + "   ← 浏览器打开这个")
    print(f"  真实数据库    {STORE.path}")
    print(f"  AI 专用表     {[t for t in STORE.tables() if t.startswith('ai_')]}")
    print(f"  大模型        {'已配置 ' + E.AI_LLM_MODEL if E.AI_LLM_API_KEY else '未配置 → 规则兜底（功能与落库均正常）'}")
    print(f"  凭据来源      {E.LLM_ENV_FILE or '环境变量'}（只显示路径，不打印密钥）")
    print(f"  默认用户      user_id={DEFAULT_USER_ID}（后端未补传 user_id 时启用，见【预留位 ②】）")
    print(f"  访问令牌      {'已启用 AI_SERVICE_TOKEN 校验' if SERVICE_TOKEN else '未启用（本地开发）'}")
    print("-" * 72)
    print("  对接后端：deploy/.env 里填 AI_API_BASE_URL=http://%s:%d/ai/chat" % (HOST, PORT))
    print("  可用端点：")
    for m, p in [("POST", "/ai/chat  ← 对齐 call_ai()"), ("POST", "/ai/options"),
                 ("POST", "/ai/plan/generate"), ("POST", "/ai/plan/onboard/decide"),
                 ("GET", "/ai/plan/options"), ("GET|POST", "/ai/plan/table"),
                 ("POST", "/ai/plan/rollover"), ("POST", "/ai/plan/dedupe"),
                 ("POST", "/ai/plan/diagnose"), ("POST", "/ai/plan/decide"),
                 ("GET", "/ai/plan/revisions"), ("POST", "/ai/homework/grade"),
                 ("GET", "/ai/report?period=week|month"), ("GET|POST", "/ai/prefs"),
                 ("GET", "/healthz"), ("GET", "/ai/schema")]:
        print(f"    {m:<8} {p}")
    print("=" * 72)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
