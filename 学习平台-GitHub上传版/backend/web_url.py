#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""网址版：单端口同时提供网页 + /ai/* 接口（本机 / 局域网）。

和「双击 HTML」的区别：
  - 双击 HTML 走 file://，页面的 AI 地址是 127.0.0.1:8020；
  - 本服务把网页挂在 http://<本机IP>:8030/，页面自动同源调用 /ai/*；
  - 每次刷新都重新读取顶层「学习平台-双击打开.html」，
    所以重新运行 build_ai_ui.py 后，同一个网址立刻就是最新版，不用重新发布。

启动：python web_url.py          默认 0.0.0.0:8030
      PORT=9000 python web_url.py
注意：这是本机 / 局域网网址，不是公网固定域名；公网访问需要额外托管或隧道。
"""
from __future__ import annotations

import os
import socket
import sys
from http.server import ThreadingHTTPServer
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

INDEX_FILE = os.path.abspath(os.path.join(ROOT, "..", "..", "学习平台-双击打开.html"))
FALLBACK_INDEX = os.path.join(ROOT, "web", "index.html")

os.environ.setdefault("AI_SERVICE_HOST", "0.0.0.0")
os.environ.setdefault("AI_SERVICE_PORT", os.getenv("PORT", "8030"))
# 网址版由「同一台电脑 / 同一局域网」访问；公网部署时请改用带访问码的网关。
os.environ["AI_SERVICE_TOKEN"] = ""
os.environ.setdefault("AI_DB_PATH", os.path.join(ROOT, "learning_platform.db"))

import ai_service  # noqa: E402  (环境变量必须先设置)


def _lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        try:
            return socket.gethostbyname(socket.gethostname())
        except OSError:
            return "127.0.0.1"


def _serve_index(handler) -> None:
    path = INDEX_FILE if os.path.isfile(INDEX_FILE) else FALLBACK_INDEX
    try:
        with open(path, "r", encoding="utf-8") as f:
            return handler._send_html(f.read())
    except OSError:
        return handler._send_html(
            "<meta charset='utf-8'><h3>找不到 学习平台-双击打开.html</h3>"
            "<p>请确认它和 _SOURCE 文件夹在同一层。</p>", 404)


_orig_dispatch = ai_service.Handler._dispatch


def _dispatch(self, method: str):
    path = urlparse(self.path).path.rstrip("/") or "/"
    if method == "GET" and path in ("/", "/index.html"):
        return _serve_index(self)
    return _orig_dispatch(self, method)


ai_service.Handler._dispatch = _dispatch


def main() -> None:
    host = os.getenv("AI_SERVICE_HOST", "0.0.0.0")
    port = int(os.getenv("AI_SERVICE_PORT", "8030"))
    ip = _lan_ip()
    print("=" * 64)
    print("学研课堂 · 网址版（单端口：网页 + AI）")
    print(f"  本机访问   http://127.0.0.1:{port}/")
    print(f"  局域网访问 http://{ip}:{port}/   （组员需在同一 WiFi / 局域网）")
    print(f"  网页文件   {INDEX_FILE}")
    print(f"  AI 接口    /ai/*  （与网页同源）")
    print(f"  数据库     {ai_service.STORE.path}")
    print(f"  大模型     {'已配置 ' + ai_service.E.AI_LLM_MODEL if ai_service.E.AI_LLM_API_KEY else '未配置，走规则兜底'}")
    print("  修改网页后重新运行 build_ai_ui.py，刷新本网址即最新版。")
    print("=" * 64)
    ThreadingHTTPServer((host, port), ai_service.Handler).serve_forever()


if __name__ == "__main__":
    main()
