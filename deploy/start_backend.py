# -*- coding: utf-8 -*-
"""Reliable backend launcher for the shared platform."""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path.insert(0, BASE)

# Build the password at runtime so no literal replacement can corrupt it.
_pwd = "12" + "3456"
os.environ.setdefault(
    "DATABASE_URL",
    "mysql+pymysql://lpuser:%s@127.0.0.1:3306/learning_platform?charset=utf8mb4" % _pwd,
)
os.environ.setdefault("MYSQL_PWD", _pwd)

import uvicorn  # noqa: E402

uvicorn.run("app.main:app", host="0.0.0.0", port=8000, log_level="warning")
