#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One-shot self-check for the local AI service on 127.0.0.1:8020."""
import json
import os
import re
import sys
import urllib.request

BASE = "http://127.0.0.1:8020"
def _read_token():
    """Read the token from START-HERE.bat so both sides always match."""
    try:
        bat = os.path.join(os.path.dirname(os.path.abspath(__file__)), "START-HERE.bat")
        with open(bat, "r", encoding="utf-8", errors="ignore") as fh:
            m = re.search(r'AI_SERVICE_TOKEN=([^\s"\r\n]+)', fh.read())
            if m:
                return m.group(1)
    except OSError:
        pass
    return "demo-token"


TOKEN = _read_token()


def call(path, payload=None, timeout=60):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        BASE + path,
        data=data,
        method="POST" if data is not None else "GET",
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + TOKEN,
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


print("=" * 64)
print("  AI Service Self-Check   http://127.0.0.1:8020")
print("=" * 64)

try:
    h = call("/healthz", timeout=8)
    d = h.get("data", {})
    print("[1/3] /healthz          OK   model=%s  real_db=%s"
          % (d.get("model"), d.get("data_from_real_db")))
except Exception as exc:
    print("[1/3] /healthz          FAIL %s" % exc)
    print()
    print("  >>> AI service is NOT running.")
    print("  >>> Double-click START-HERE.bat and keep the black")
    print("  >>> 'AI-Service-8020' window open, then run this again.")
    sys.exit(1)

try:
    o = call("/ai/plan/options", timeout=15)
    opts = o.get("data", {}).get("options", [])
    print("[2/3] /ai/plan/options  OK   %d options" % len(opts))
except Exception as exc:
    print("[2/3] /ai/plan/options  FAIL %s" % exc)

try:
    c = call("/ai/chat",
             {"messages": [{"role": "user", "content": "Reply with exactly: AI OK"}]},
             timeout=60)
    text = (c.get("content") or c.get("answer") or "").replace(chr(10), " ")
    print("[3/3] /ai/chat          OK   reply=%s" % text[:100])
except Exception as exc:
    print("[3/3] /ai/chat          FAIL %s" % exc)

print("=" * 64)
print("  All OK = AI in the web page is ready.")
print("  Keep the black service window open while using the page.")
print("=" * 64)
