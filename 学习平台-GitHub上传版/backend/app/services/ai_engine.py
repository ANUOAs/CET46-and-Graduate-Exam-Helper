#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""学研课堂 · AI 学习助手内核（对齐真实工程 / 零第三方依赖）

对应工程：deploy/app/  FastAPI + SQLAlchemy + SQLite(learning_platform.db)
设计原则：
  1. 所有数值从【真实数据库】用 SQL 聚合，大模型不参与任何计算；
  2. LLM 只负责排布与文案，输出结构化 JSON，返回后校验 evidence；
  3. 未配置大模型 API 时用规则兜底，全流程照样跑通、数据照样落库；
  4. 不改动现有 15 张表的结构，只 CREATE TABLE IF NOT EXISTS 新增 AI 专用表。

【预留位 ①】大模型 API：见 LLMClient / get_llm_client()，环境变量
             AI_LLM_BASE_URL / AI_LLM_API_KEY / AI_LLM_MODEL。API 由本模块负责人配置。
【预留位 ②】用户身份：deploy/app/routers/ai.py 的 call_ai() 目前只 POST messages，
             不携带 user_id，服务无法按人查库。需在 call_ai 里加 1 个参数、1 个字段（见接入说明）。
【预留位 ③】数据源：Store 类封装全部 SQL；换 MySQL / 改成调后端 HTTP 接口时，
             继承 Store 重写同名方法即可，业务层 run_* 无需改动。
【预留位 ④】路由挂载：run_chat / run_plan_generate / run_diagnose / run_decide /
             run_grade / run_report 是六个纯函数入口，可由后端同学挂到任意 FastAPI 路由。

可直接 `python ai_engine.py` 跑全流程自测（会复制一份数据库副本，不污染原库）。
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import sys
import threading
import time
from datetime import date, datetime, timedelta
from typing import Any

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PROMPT_VERSION = "ai-v1.0-20261124"


# ---------------------------------------------------------------------------
# 0. 配置：全部可用环境变量覆盖，不写死任何路径
# ---------------------------------------------------------------------------

def default_db_path() -> str:
    """优先指向统一真实数据库：教育平台/数据库/learning_platform.db。

    这样后端 FastAPI 与 AI 服务共用同一份库，不再各自写散落的副本。
    找不到统一库时再回退到同工程 deploy/learning_platform.db。
    """
    here = os.path.dirname(os.path.abspath(__file__))
    # here = .../deploy/app/services -> 依次向上到 deploy、资料共享新版、教育平台
    deploy = os.path.dirname(os.path.dirname(here))
    workspace = os.path.dirname(os.path.dirname(os.path.dirname(deploy)))
    central = os.path.join(workspace, "数据库", "learning_platform.db")
    if os.path.isfile(central):
        return central
    for base in (here, os.path.dirname(here), deploy):
        for cand in (os.path.join(base, "learning_platform.db"),
                     os.path.join(base, "deploy", "learning_platform.db")):
            if os.path.isfile(cand):
                return cand
    return os.path.join(os.getcwd(), "learning_platform.db")


AI_DB_PATH = os.getenv("AI_DB_PATH", default_db_path())


def load_local_llm_env() -> str:
    """自动读取 deploy/ai_llm.env，让双击 bat 就能用上真实大模型，无需手动设环境变量。

    单独用一个文件而不是 deploy/.env：后端 pydantic-settings 的 Settings 没有声明
    AI_LLM_* 字段，写进 .env 会让后端启动时报「额外字段不允许」；单独文件也便于
    把密钥排除在提交/分享之外。环境变量优先级更高（os.environ.setdefault）。
    """
    here = os.path.dirname(os.path.abspath(__file__))
    deploy = os.path.dirname(os.path.dirname(here))
    candidates = [
        os.getenv("AI_LLM_ENV_FILE", ""),
        os.path.join(deploy, "ai_llm.env"),
        os.path.join(here, "ai_llm.env"),
        os.path.join(os.getcwd(), "ai_llm.env"),
    ]
    for path in candidates:
        if not path or not os.path.isfile(path):
            continue
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, value = line.split("=", 1)
                    key, value = key.strip(), value.strip().strip('"').strip("'")
                    if key.startswith("AI_LLM_") and value:
                        os.environ.setdefault(key, value)
        except OSError:
            continue
        return path
    return ""


LLM_ENV_FILE = load_local_llm_env()

# 【预留位 ①】大模型 API —— 优先环境变量，其次 deploy/ai_llm.env，最后规则兜底
AI_LLM_BASE_URL = os.getenv("AI_LLM_BASE_URL", "https://api.openai.com/v1")
AI_LLM_API_KEY = os.getenv("AI_LLM_API_KEY", "")
AI_LLM_MODEL = os.getenv("AI_LLM_MODEL", "gpt-4o-mini")
AI_LLM_TIMEOUT = int(os.getenv("AI_LLM_TIMEOUT", "60"))

# 网页弹窗里允许切换的模型白名单（只放行本端点实测可用的模型，避免任意字符串注入）
AVAILABLE_MODELS = ("deepseek-flash", "deepseek-v4-pro", "deepseek-chat")


# ---------------------------------------------------------------------------
# 1. 数据层：Store 封装全部 SQL（【预留位 ③】换数据库只改这里）
# ---------------------------------------------------------------------------

AI_SCHEMA = """
-- 只新增 AI 专用表，绝不 ALTER 现有表
CREATE TABLE IF NOT EXISTS ai_quiz_record (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  course_id INTEGER,
  kp_name TEXT NOT NULL,
  is_correct INTEGER NOT NULL,
  answered_at TEXT NOT NULL,
  source TEXT DEFAULT 'quiz'
);
CREATE INDEX IF NOT EXISTS ix_ai_quiz_user ON ai_quiz_record(user_id, answered_at);

CREATE TABLE IF NOT EXISTS ai_homework_grade (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  problem_id TEXT,
  language TEXT,
  code TEXT,
  score REAL,
  max_score REAL DEFAULT 100,
  dimensions_json TEXT,
  issues_json TEXT,
  suggestions_json TEXT,
  knowledge_points_json TEXT,
  summary TEXT,
  prompt_version TEXT,
  model TEXT,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_ai_grade_user ON ai_homework_grade(user_id, created_at);

CREATE TABLE IF NOT EXISTS ai_preference (
  user_id INTEGER PRIMARY KEY,
  answer_style TEXT DEFAULT 'auto',
  plan_mode TEXT DEFAULT '夯实基础',
  grading_focus TEXT DEFAULT '正确性优先',
  feedback_depth TEXT DEFAULT '给分+提示',
  report_view TEXT DEFAULT '学生自查',
  daily_minutes_cap INTEGER,
  avoid_new_tasks INTEGER DEFAULT 0,
  reject_reasons TEXT DEFAULT '[]',
  updated_at TEXT
);

CREATE TABLE IF NOT EXISTS ai_plan_constraint (
  user_id INTEGER PRIMARY KEY,
  plan_mode TEXT,
  daily_minutes INTEGER,
  exam_date TEXT,
  priority TEXT,
  goal TEXT,
  major TEXT,
  subjects TEXT,
  updated_at TEXT
);

CREATE TABLE IF NOT EXISTS ai_plan_revision (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  plan_id INTEGER NOT NULL,
  trigger_type TEXT,
  stats_json TEXT,
  adjustments_json TEXT,
  decision TEXT DEFAULT 'pending',
  accepted_indexes TEXT,
  reject_reason TEXT,
  version_no INTEGER,
  new_plan_id INTEGER,
  expires_at TEXT,
  created_at TEXT NOT NULL,
  decided_at TEXT
);

CREATE TABLE IF NOT EXISTS ai_call_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  module TEXT,
  prompt_version TEXT,
  model TEXT,
  latency_ms INTEGER,
  ok INTEGER,
  note TEXT,
  created_at TEXT NOT NULL
);
"""

DEFAULT_PREFS = {
    "answer_style": "auto", "plan_mode": "夯实基础",
    "grading_focus": "正确性优先", "feedback_depth": "给分+提示",
    "report_view": "学生自查", "daily_minutes_cap": None,
    "avoid_new_tasks": 0, "reject_reasons": "[]",
}


# AI 服务是多线程 HTTP 服务，而 SQLite 连接不能跨线程并发执行；
# 生成计划时页面每 8 秒还会 ping /healthz。所有 Store 操作共用一把锁，
# 避免「cannot commit - no transaction is active」这类并发错误。
_STORE_LOCK = threading.RLock()


class Store:
    """【预留位 ③】数据源适配层。

    默认直连工程自带的 SQLite 文件。若后端改用 MySQL，或希望 AI 模块
    只通过 HTTP 调后端接口取数：继承本类，重写下面这 6 个方法即可，
    业务层 run_* / Prompt / 校验逻辑一行都不用改。
      - con              数据库连接（SQLiteProvider 使用）
      - query(sql, args) 只读查询，返回 list[dict]
      - execute(sql,args) 写操作，返回 lastrowid
      - now()            当前时间字符串
      - tables()         现有表名列表（自检用）
      - close()
    """

    def __init__(self, db_path: str | None = None):
        self.path = db_path or AI_DB_PATH
        with _STORE_LOCK:
            self.con = sqlite3.connect(self.path, check_same_thread=False)
            self.con.row_factory = sqlite3.Row
            self.con.executescript(AI_SCHEMA)
            # 老库兼容：CREATE TABLE IF NOT EXISTS 不会补列，逐列检查再 ALTER
            cols = {r["name"] for r in self.con.execute("PRAGMA table_info(ai_plan_constraint)")}
            for col in ("goal", "major", "subjects"):
                if col not in cols:
                    self.con.execute("ALTER TABLE ai_plan_constraint ADD COLUMN %s TEXT" % col)
            self.con.commit()

    def query(self, sql: str, args: tuple = ()) -> list[dict]:
        with _STORE_LOCK:
            return [dict(r) for r in self.con.execute(sql, args).fetchall()]

    def one(self, sql: str, args: tuple = ()) -> dict | None:
        with _STORE_LOCK:
            r = self.con.execute(sql, args).fetchone()
            return dict(r) if r else None

    def execute(self, sql: str, args: tuple = ()) -> int:
        with _STORE_LOCK:
            cur = self.con.execute(sql, args)
            self.con.commit()
            return cur.lastrowid

    def now(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def tables(self) -> list[str]:
        return [r["name"] for r in self.query(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]

    def close(self) -> None:
        with _STORE_LOCK:
            self.con.close()


class HttpStore(Store):
    """【预留位 ③-备选】后端接口就绪后可继承此类改成 HTTP 取数，无需改业务层。

    需要后端提供的只读端点（返回 JSON 数组，字段名与 SQLite 列名一致）：
      GET /internal/ai/learning-progress?user_id=&start=&end=
      GET /internal/ai/plan-tasks?user_id=&start=&end=
      GET /internal/ai/quiz-records?user_id=&start=&end=
      GET /internal/ai/homework-grades?user_id=&start=&end=
      GET /internal/ai/courses?user_id=
      POST /internal/ai/write   统一写端点（table + payload）
    当前为空壳，AI_DATA_SOURCE=http 时须由后端同学实现；默认 sqlite 路径不受影响。
    """

    def __init__(self, db_path: str | None = None):
        raise NotImplementedError(
            "【预留位 ③】HttpStore 待实现：把你自己的 API 地址填进来，"
            "或继续使用默认 Store（直连 learning_platform.db）。")




class MySQLStore(Store):
    """MySQL 数据源适配层：保持与 Store 相同接口，业务层 run_* 无需改动。

    通过环境变量启用：AI_DATA_SOURCE=mysql
    连接参数：MYSQL_HOST / MYSQL_PORT / MYSQL_USER / MYSQL_PWD / MYSQL_DB
    SQL 里的 `?` 占位符自动转换为 MySQL 的 `%s`。
    """
    _CFG = None

    @classmethod
    def cfg(cls):
        if cls._CFG is None:
            cls._CFG = dict(
                host=os.getenv("MYSQL_HOST", "127.0.0.1"),
                port=int(os.getenv("MYSQL_PORT", "3306")),
                user=os.getenv("MYSQL_USER", "lpuser"),
                password=os.getenv("MYSQL_PWD", "123456"),
                database=os.getenv("MYSQL_DB", "learning_platform"),
                charset="utf8mb4",
                autocommit=True,
            )
        return cls._CFG

    def __init__(self, db_path: str | None = None):
        import pymysql
        self._pymysql = pymysql
        cfg = self.cfg()
        self.path = "MySQL://%s:%s@%s:%s/%s" % (
            cfg["user"], "***", cfg["host"], cfg["port"], cfg["database"])
        self.con = pymysql.connect(**cfg)
        # AI 专用表若不存在则建（转换 SQLite DDL -> MySQL）
        with _STORE_LOCK:
            with self.con.cursor() as cur:
                for ddl in _ai_schema_mysql():
                    try:
                        cur.execute(ddl)
                    except Exception:
                        pass
        self._ensure_columns()

    def _ensure_columns(self):
        # 旧库迁移过来的 AI 表可能缺列，启动时按 AI_SCHEMA 自动对齐所有 AI 表，
        # 避免 Unknown column 报错。MySQL 的 TEXT 列不能有 DEFAULT，需剥掉。
        try:
            for table, coldefs in _ai_column_defs().items():
                cols = {r["COLUMN_NAME"] for r in self.query(
                    "SELECT COLUMN_NAME FROM information_schema.COLUMNS "
                    "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='%s'" % table)}
                for col, coldef in coldefs.items():
                    if col not in cols:
                        with self.con.cursor() as cur:
                            cur.execute("ALTER TABLE `%s` ADD COLUMN `%s` %s" % (table, col, coldef))
        except Exception:
            pass

    @staticmethod
    def _conv(sql: str) -> str:
        """SQLite SQL -> MySQL SQL：
        1) `?` 占位符 -> `%s`
        2) `ON CONFLICT(col) DO UPDATE SET a=excluded.a` -> `ON DUPLICATE KEY UPDATE a=VALUES(a)`
        """
        sql = sql.replace("?", "%s")
        # ON CONFLICT(<col>) DO UPDATE SET ...excluded.x... -> ON DUPLICATE KEY UPDATE ...VALUES(x)...
        m = re.search(r"ON\s+CONFLICT\s*\([^)]*\)\s*DO\s+UPDATE\s+SET\s+(.*)$", sql, re.I | re.S)
        if m:
            assignments = m.group(1)
            assignments = re.sub(r"\bexcluded\.(\w+)", r"VALUES(\1)", assignments)
            sql = sql[:m.start()] + "ON DUPLICATE KEY UPDATE " + assignments
        return sql

    def query(self, sql: str, args: tuple = ()) -> list[dict]:
        with _STORE_LOCK:
            with self.con.cursor(self._pymysql.cursors.DictCursor) as cur:
                cur.execute(self._conv(sql), args)
                return cur.fetchall() or []

    def one(self, sql: str, args: tuple = ()) -> dict | None:
        with _STORE_LOCK:
            with self.con.cursor(self._pymysql.cursors.DictCursor) as cur:
                cur.execute(self._conv(sql), args)
                return cur.fetchone()

    def execute(self, sql: str, args: tuple = ()) -> int:
        with _STORE_LOCK:
            with self.con.cursor() as cur:
                cur.execute(self._conv(sql), args)
                return cur.lastrowid or 0

    def now(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def tables(self) -> list[str]:
        return [r["TABLE_NAME"] for r in self.query(
            "SELECT TABLE_NAME FROM information_schema.TABLES "
            "WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME")]

    def close(self) -> None:
        with _STORE_LOCK:
            self.con.close()


def _ai_column_defs() -> dict:
    """从 AI_SCHEMA 解析 {表名: {列名: MySQL列定义}}，供缺列自动补齐使用。
    MySQL 的 TEXT/BLOB 列不允许 DEFAULT，需剥掉。"""
    out = {}
    for stmt in AI_SCHEMA.split(";"):
        stmt = stmt.strip()
        if not stmt.upper().startswith("CREATE TABLE"):
            continue
        m = re.search(r'CREATE\s+TABLE\s+IF\s+NOT\s+EXISTS\s+(\w+)', stmt, re.I)
        if not m:
            continue
        table = m.group(1)
        body = stmt[stmt.find("(") + 1:stmt.rfind(")")]
        cols = {}
        for line in body.split("\n"):
            mm = re.match(r'\s*(\w+)\s+(INTEGER|TEXT|REAL|NUMERIC)(.*)', line, re.I)
            if not mm:
                continue
            col, typ, rest = mm.group(1), mm.group(2).upper(), mm.group(3)
            rest = rest.strip().rstrip(",")
            # 剥掉 TEXT 的 DEFAULT（MySQL 不允许）
            if typ == "TEXT":
                rest = re.sub(r'\s*DEFAULT\s+\S+', '', rest, flags=re.I)
                if "PRIMARY KEY" in rest.upper():
                    rest = "NOT NULL"
            defn = typ + (" " + rest if rest else "")
            cols[col] = defn.strip()
        if cols:
            out[table] = cols
    return out


def _ai_schema_mysql() -> list[str]:
    """把 AI_SCHEMA 里的 SQLite CREATE TABLE 转成 MySQL DDL 列表。"""
    out = []
    for stmt in AI_SCHEMA.split(";"):
        stmt = stmt.strip()
        if not stmt.upper().startswith("CREATE TABLE"):
            continue
        m = re.search(r'CREATE\s+TABLE\s+IF\s+NOT\s+EXISTS\s+(\w+)', stmt, re.I)
        if not m:
            continue
        name = m.group(1)
        body = stmt[stmt.find("(") + 1:stmt.rfind(")")]
        parts, depth, cur = [], 0, ""
        for ch in body:
            if ch == "(":
                depth += 1; cur += ch
            elif ch == ")":
                depth -= 1; cur += ch
            elif ch == "," and depth == 0:
                parts.append(cur.strip()); cur = ""
            else:
                cur += ch
        if cur.strip():
            parts.append(cur.strip())
        cols = []
        pk = []
        for p in parts:
            if p.upper().startswith("PRIMARY KEY"):
                mm = re.search(r'PRIMARY\s+KEY\s*\(([^)]+)\)', p, re.I)
                if mm:
                    pk = [x.strip() for x in mm.group(1).split(",")]
                continue
            if p.upper().startswith(("CREATE INDEX", "UNIQUE", "CHECK", "CONSTRAINT", "FOREIGN", "INDEX")):
                continue
            mm = re.match(r'(\w+)\s+([A-Z]+(?:\([^)]*\))?)', p)
            if not mm:
                continue
            col, typ = mm.group(1), mm.group(2).upper()
            rest = p[mm.end():]
            if "INT" in typ:
                mt = "BIGINT" if typ.startswith("BIG") else "INT"
            elif "REAL" in typ or "FLOAT" in typ or "DOUBLE" in typ:
                mt = "DOUBLE"
            elif "BLOB" in typ:
                mt = "LONGBLOB"
            else:
                mt = "TEXT"
            dm = re.search(r'DEFAULT\s+(\'[^\']*\'|-?\d+\.?\d*)', rest, re.I)
            # MySQL TEXT 列不能带默认值，有默认值时用 VARCHAR
            if dm and mt == "TEXT":
                mt = "VARCHAR(512)"
            cs = "`%s` %s" % (col, mt)
            if "AUTOINCREMENT" in rest.upper():
                cs += " AUTO_INCREMENT"
            if "NOT NULL" in rest.upper():
                cs += " NOT NULL"
            if "PRIMARY KEY" in rest.upper():
                pk = [col]
            if dm:
                cs += " DEFAULT " + dm.group(1)
            cols.append(cs)
        if pk:
            cols.append("PRIMARY KEY (%s)" % ",".join("`%s`" % c for c in pk))
        out.append("CREATE TABLE IF NOT EXISTS `%s` (%s) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4" % (
            name, ",".join(cols)))
    return out


def get_store(db_path: str | None = None) -> Store:
    """数据源工厂。AI_DATA_SOURCE=http 时走预留的 HttpStore。"""
    src = os.getenv("AI_DATA_SOURCE", "sqlite").lower()
    if src == "http":
        return HttpStore(db_path)
    if src == "mysql":
        return MySQLStore(db_path)
    return Store(db_path)


# ---------------------------------------------------------------------------
# 2. 统计层：全部数值由真实 SQL 聚合，LLM 不参与
# ---------------------------------------------------------------------------

ALLOWED_METRICS = {
    "total_study_minutes", "avg_progress", "completion_rate",
    "active_days", "avg_daily_minutes", "homework_avg_score",
    "planned_tasks", "done_tasks", "course_count", "accuracy",
}


def build_stats(store: Store, user_id: int, period: str = "week",
                plan_id: int | None = None) -> dict[str, Any]:
    """从 learning_progress / plan_tasks / ai_quiz_record / ai_homework_grade 聚合。

    每个字段都能在数据库里查到来源（source_tables 里逐项列明），用于答辩举证。
    """
    days = 7 if period == "week" else 30
    end = date.today()
    start = end - timedelta(days=days - 1)
    s, e = start.isoformat(), end.isoformat()

    progress = store.query(
        "SELECT course_id, progress, last_position, updated_at FROM learning_progress "
        "WHERE user_id=? AND substr(updated_at,1,10) BETWEEN ? AND ?",
        (user_id, s, e))
    total_seconds = sum(float(p.get("last_position") or 0) for p in progress)
    avg_progress = round(sum(float(p.get("progress") or 0) for p in progress) / len(progress), 2) if progress else 0.0

    task_where = "sp.user_id=?" + (" AND sp.id=?" if plan_id else "")
    task_args = (user_id, plan_id) if plan_id else (user_id,)
    tasks = store.query(
        "SELECT t.id,t.title,t.status,t.due_date FROM plan_tasks t "
        "JOIN study_plans sp ON sp.id=t.plan_id WHERE " + task_where, task_args)
    done = sum(1 for t in tasks if t["status"] == "done")

    active_days = store.one(
        "SELECT COUNT(DISTINCT substr(updated_at,1,10)) AS n FROM learning_progress "
        "WHERE user_id=? AND substr(updated_at,1,10) BETWEEN ? AND ?", (user_id, s, e))["n"]

    weak_rows = store.query(
        "SELECT kp_name, SUM(is_correct)*1.0/COUNT(*) AS acc, COUNT(*) AS n "
        "FROM ai_quiz_record WHERE user_id=? AND substr(answered_at,1,10) BETWEEN ? AND ? "
        "GROUP BY kp_name HAVING acc < 0.5 AND n >= 2 ORDER BY acc", (user_id, s, e))
    weak = [{"name": r["kp_name"], "accuracy": round(r["acc"], 2),
             "attempts": r["n"], "source": "ai_quiz_record"} for r in weak_rows]

    grade = store.one(
        "SELECT AVG(score) AS a, COUNT(*) AS n FROM ai_homework_grade "
        "WHERE user_id=? AND substr(created_at,1,10) BETWEEN ? AND ?", (user_id, s, e))

    return {
        "period": period,
        "start": s, "end": e,
        "total_study_minutes": round(total_seconds / 60, 1),
        "avg_progress": avg_progress,
        "course_count": len({p["course_id"] for p in progress}),
        "planned_tasks": len(tasks),
        "done_tasks": done,
        "completion_rate": round(done / len(tasks), 2) if tasks else 0.0,
        "active_days": active_days,
        "avg_daily_minutes": round(total_seconds / 60 / days, 1),
        "homework_avg_score": round(grade["a"], 1) if grade and grade["a"] is not None else None,
        "homework_count": grade["n"] if grade else 0,
        "weak_points": weak,
        # 兼容前端 Report.vue 原有字段
        "records": [{"course_id": p["course_id"], "progress": p["progress"],
                     "last_position": p["last_position"]} for p in progress],
        "source_tables": {
            "total_study_minutes/avg_progress/records": "learning_progress",
            "planned_tasks/done_tasks/completion_rate": "study_plans JOIN plan_tasks",
            "weak_points": "ai_quiz_record",
            "homework_avg_score": "ai_homework_grade",
        },
    }


def should_diagnose(stats: dict) -> list[str]:
    """规则触发：纯 SQL 结果判断，不让模型自己决定「你该调整了」。"""
    hits = []
    if stats["planned_tasks"] and stats["completion_rate"] < 0.5:
        hits.append(f"计划完成率 {stats['completion_rate']:.0%} < 50%")
    if stats["avg_daily_minutes"] < 20:
        hits.append(f"日均学习 {stats['avg_daily_minutes']} 分钟 < 20 分钟")
    for w in stats["weak_points"]:
        hits.append(f"知识点「{w['name']}」正确率 {w['accuracy']:.0%} < 50%")
    if stats["homework_avg_score"] is not None and stats["homework_avg_score"] < 60:
        hits.append(f"作业平均分 {stats['homework_avg_score']} < 60")
    return hits


# ---------------------------------------------------------------------------
# 3. 画像层：一次构建，四个模块共用
# ---------------------------------------------------------------------------

STYLE_INSTRUCTIONS = {
    "详细拆解": "讲得细致一些，把来龙去脉和关键原理说透；例子只在有助于理解时自然带入，不必刻意凑数。",
    "简洁速答": "用最简洁的话把答案讲清楚，紧扣问题，不铺陈、不举多余的例子。",
    "深度拓展": "在讲清答案的基础上，自然地补充关联考点或易错点；只写真正相关的，不要为凑数硬加。",
}


def get_prefs(store: Store, user_id: int) -> dict:
    row = store.one("SELECT * FROM ai_preference WHERE user_id=?", (user_id,))
    if not row:
        store.execute(
            "INSERT INTO ai_preference (user_id,answer_style,plan_mode,grading_focus,"
            "feedback_depth,report_view,avoid_new_tasks,reject_reasons,updated_at) "
            "VALUES (?,?,?,?,?,?,0,'[]',?)",
            (user_id, DEFAULT_PREFS["answer_style"], DEFAULT_PREFS["plan_mode"],
             DEFAULT_PREFS["grading_focus"], DEFAULT_PREFS["feedback_depth"],
             DEFAULT_PREFS["report_view"], store.now()))
        row = store.one("SELECT * FROM ai_preference WHERE user_id=?", (user_id,))
    return row


def save_prefs(store: Store, user_id: int, patch: dict) -> dict:
    allowed = {"answer_style", "plan_mode", "grading_focus", "feedback_depth",
               "report_view", "daily_minutes_cap", "avoid_new_tasks"}
    fields = {k: v for k, v in patch.items() if k in allowed}
    if fields:
        sets = ",".join(f"{k}=?" for k in fields)
        store.execute(f"UPDATE ai_preference SET {sets}, updated_at=? WHERE user_id=?",
                      (*fields.values(), store.now(), user_id))
    return get_prefs(store, user_id)


def resolve_style(stats: dict, prefs: dict, override: str | None = None) -> tuple[str, str]:
    if override and override in STYLE_INSTRUCTIONS:
        return override, "user"
    chosen = prefs.get("answer_style") or "auto"
    if chosen != "auto":
        return chosen, "user"
    return ("详细拆解" if (stats["weak_points"] or stats["completion_rate"] < 0.5)
            else "简洁速答"), "auto"


def get_course_context(store: Store, course_id: int | None) -> dict:
    if course_id is None:
        row = store.one("SELECT id,title,outline FROM courses ORDER BY id LIMIT 1")
    else:
        row = store.one("SELECT id,title,outline FROM courses WHERE id=?", (course_id,))
    if not row:
        # 网页真实课程目录里的 id 与演示库 courses 表不一定一致（如考研 408 = 6）；
        # 查不到时回退到网页目录，保证计划上下文也是用户选的那门课。
        try:
            wanted = int(course_id) if course_id is not None else None
        except (TypeError, ValueError):
            wanted = None
        for c in _load_catalog_courses():
            if wanted is not None and c["id"] != wanted:
                continue
            outline = [{"title": ch["title"],
                        "lessons": [{"title": x} for x in ch["lessons"]]}
                       for ch in c["chapters"]]
            return {"course_id": c["id"], "title": c["title"],
                    "outline": outline,
                    "chapters": [ch["title"] for ch in c["chapters"]]}
        return {"course_id": None, "title": "", "outline": []}
    try:
        outline = json.loads(row["outline"] or "[]")
    except Exception:
        outline = [{"title": row["outline"] or "", "lessons": []}]
    chapters = [c.get("title", "") for c in outline] if isinstance(outline, list) else []
    return {"course_id": row["id"], "title": row["title"],
            "outline": outline, "chapters": chapters}


def build_context(store: Store, user_id: int, stats: dict,
                  course_id: int | None = None, style_override: str | None = None) -> dict:
    prefs = get_prefs(store, user_id)
    style, style_src = resolve_style(stats, prefs, style_override)
    course = get_course_context(store, course_id)
    constraints = store.one("SELECT * FROM ai_plan_constraint WHERE user_id=?", (user_id,)) or {}
    return {
        "profile": {
            "level": "基础薄弱" if stats["weak_points"] else "稳步推进",
            "weak_points": stats["weak_points"],
            "completion_rate": stats["completion_rate"],
            "study_minutes_7d": stats["total_study_minutes"],
            "avg_progress": stats["avg_progress"],
            "data_range": f"{stats['start']}~{stats['end']}",
        },
        "prefs": {
            "answer_style": style, "answer_style_source": style_src,
            "plan_mode": prefs.get("plan_mode"), "grading_focus": prefs.get("grading_focus"),
            "feedback_depth": prefs.get("feedback_depth"), "report_view": prefs.get("report_view"),
            "daily_minutes_cap": prefs.get("daily_minutes_cap"),
            "avoid_new_tasks": bool(prefs.get("avoid_new_tasks")),
        },
        "user_constraints": {k: constraints.get(k) for k in
                             ("plan_mode", "daily_minutes", "exam_date", "priority")},
        "course_context": course,
        "stats": stats,
    }


# ---------------------------------------------------------------------------
# 4. Prompt 层：4 份模板 + 调整建议模板，可直接抄进《AI辅助开发提示词详细记录》
# ---------------------------------------------------------------------------

HARD_RULES = """硬性约束：
1. 【统计事实】由系统从数据库聚合，禁止修改、推算或补充任何数值。
2. 不得编造画像中不存在的课程、知识点、成绩或学习时长。
3. 必须严格按指定的 JSON Schema 输出，不要输出 Markdown 或解释文字。
4. AI 生成内容可能有误，需由用户核实；教师端可覆写 AI 结论。"""


STEP_RULES = {
    "详细拆解": "按思路自然分步，步数按讲清楚的需要定（通常 2~4 步），例子只在有助理解时带入",
    "简洁速答": "直接给结论，steps 最多 2 步；能一段话说清就不必拆步",
    "深度拓展": "讲清答案后自然补充关联考点或易错点，只写确实相关的，步数灵活",
}


def build_qa_prompt(ctx: dict, messages: list[dict]) -> dict[str, str]:
    style = ctx["prefs"]["answer_style"]
    question = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
    return {
        "system": f"你是「学研课堂」AI 答疑助教，由 DeepSeek 大模型驱动，面向大学生解答任何学科问题。\n"
                  f"用你自己自然的语言风格，像一位耐心的老师那样，把问题讲清楚、讲明白。\n"
                  f"不要把自己局限在某门课程或某类考试（如四级、六级、考研）范围内：用户问什么就认真答什么，"
                  f"用通用知识、教材知识与推理能力自由作答。\n"
                  f"【课程上下文】与用户薄弱点仅供参考、用于个性化补充，不构成回答边界；"
                  f"问题超出当前课程范围时正常作答即可，不要推脱、不要只说「超出范围请查教材」。\n\n"
                  f"【讲解风格 · 保持自然，别写成模板】\n"
                  f"- 用完整、连贯的句子和自然段讲解，句子之间要有自然的衔接；"
                  f"不要为凑格式把话切成一个个短句碎片。\n"
                  f"- 先把核心答案讲清楚，再按需要展开；详略由问题本身决定："
                  f"简单问题几句话讲透，复杂问题分层讲清。\n"
                  f"- 只写对理解这个问题真正有用的内容：不要复述题目，不要客套开场（如「同学你好」），"
                  f"不要为了凑结构硬加例子、自测题或拓展。没有必要的字段就留空。\n"
                  f"- 本轮风格倾向：{STYLE_INSTRUCTIONS[style]}\n"
                  f"- 排版：只用纯文本，不要用 ##、**、反引号、表格等 Markdown 记号，也不要用【】。"
                  f"确实需要分步时用 1. 2. 3. 编号，否则用自然段即可。\n\n"
                  f"{HARD_RULES}",
        "user": f"【对话历史】{json.dumps(messages[-6:], ensure_ascii=False)}\n"
                f"【当前问题】{question}\n\n"
                f"要求：用 DeepSeek 的通用知识精准、完整地解答当前问题，不受课程或考试范围限制。"
                f"{STEP_RULES[style]}如问题与用户薄弱点（{json.dumps(ctx['profile']['weak_points'], ensure_ascii=False)}）"
                f"确实相关，可自然地补一句前置知识，否则不必提。\n"
                "按下面的 JSON 结构输出（字段内容是自然语言，不要 Markdown）：\n"
                '{"answer":"完整的解答，用自然连贯的句子把问题讲清楚；'
                '可以是 1~3 个自然段，复杂问题可用 1. 2. 3. 分步",'
                '"steps":[],'
                '"key_points":[],'
                '"common_mistakes":[],'
                '"extensions":[]}\n'
                "说明：answer 是唯一主体，把主要讲解都写进去。"
                "key_points / common_mistakes / extensions 默认给空数组；"
                "只有当 answer 之外确实还有精炼的独立要点时才填，每条一句话即可，"
                "绝不要把 answer 里已经讲过的内容换个说法再抄一遍。steps 同理，非必要留空。",
    }


# ---------------------------------------------------------------------------
# 知识板块骨架：只描述「这个板块包含哪些子知识点」，不含任何数值。
# 数值（时长、完成率、正确率）一律由 build_stats() 从 SQLite 聚合，模型不得推算。
# 一级板块优先取数据库里的真实课程章节，二级子知识点由下列骨架补全。
# ---------------------------------------------------------------------------
SUBJECT_SYLLABUS = {
    "CET4": [
        ("听力", ["短篇新闻", "长对话", "听力篇章", "数字与地点细节", "主旨与推断"]),
        ("写作", ["三段式结构", "连接词与过渡", "高分句型", "常考话题模板"]),
        ("翻译", ["段落汉译英", "中国文化词汇", "长句拆分", "时态与语态"]),
        ("阅读与词汇", ["选词填空", "长篇阅读匹配", "仔细阅读", "高频核心词", "同义替换"]),
    ],
    "CET6": [
        ("听力", ["讲座与讲话", "长对话", "听力篇章", "观点态度", "笔记填空"]),
        ("阅读", ["选词填空", "长篇阅读", "仔细阅读", "词义猜测"]),
        ("写作", ["议论文三段式", "应用文格式", "高级句式", "举例论证"]),
        ("翻译", ["中国文化", "社会发展", "长难句拆分", "词汇升级"]),
    ],
    "KAOYAN_EN": [
        ("阅读理解", ["主旨大意题", "细节事实题", "推理判断题", "词义猜测题", "长难句拆解"]),
        ("完形与新题型", ["逻辑关系", "固定搭配", "七选五", "段落排序"]),
        ("写作", ["大作文三段式", "小作文格式", "高分句式", "连接词"]),
        ("翻译", ["长难句拆分", "词义选择", "中文表达"]),
    ],
    "KAOYAN_MATH": [
        ("高等数学", ["极限与连续", "导数与微分", "中值定理", "一元积分", "多元函数", "无穷级数", "微分方程"]),
        ("线性代数", ["行列式", "矩阵运算", "向量与方程组", "特征值与特征向量", "二次型"]),
        ("概率论", ["随机事件", "随机变量分布", "数字特征", "大数定律"]),
    ],
    "KAOYAN_POLITICS": [
        ("马克思主义原理", ["唯物论", "辩证法", "认识论", "历史唯物主义", "政治经济学"]),
        ("毛中特", ["毛泽东思想", "中特理论体系", "时政热点"]),
        ("史纲与思修", ["近代史脉络", "重大事件", "人生观与道德观", "法治观"]),
    ],
    "VOCAB": [
        ("核心高频词", ["四六级高频词", "考研核心词", "熟词僻义", "词组搭配"]),
        ("词汇运用", ["同义替换", "语境猜词", "词根词缀", "写作替换词"]),
    ],
    "EXAM": [
        ("真题演练", ["整套限时", "分题型专项", "错题复盘", "时间分配"]),
        ("模拟与复盘", ["模拟卷", "答题顺序", "错题归因"]),
    ],
}

SYLLABUS_KEYWORDS = (
    (("高等数学", "高数", "考研数学", "数学"), "KAOYAN_MATH"),
    (("政治", "马原", "毛中特"), "KAOYAN_POLITICS"),
    (("考研英语", "英语一", "英语二"), "KAOYAN_EN"),
    (("六级", "cet6"), "CET6"),
    (("四级", "cet4"), "CET4"),
    (("词汇", "单词"), "VOCAB"),
    (("真题", "演练"), "EXAM"),
)

# 用户先选「考试目标 → 专业 → 想学的板块」，板块骨架只描述知识结构，不含数值。
#
# 重要（用户明确纠错）：考研选专业后，只能出现「这个专业真正要考的科目」。
#   公共课（政治 / 英语）所有专业都考；
#   数学只给需要考数学的专业（计算机 / 电子信息 / 机械 / 经管）；
#   医学、法学等不考数学的专业，目录和 AI 计划里都不能出现「数学 / 英语
#   阅读以外的科目 / 计算机」等未选内容。
KAOYAN_PUBLIC_SYLLABUS = {
    "政治": ["马原", "毛中特", "史纲", "思修", "时政"],
    "英语": ["阅读理解", "完形填空", "新题型", "翻译", "写作", "词汇"],
    "数学": ["高等数学", "线性代数", "概率论"],
}
KAOYAN_MATH_MAJORS = {"计算机", "电子信息", "机械", "经管"}

KAOYAN_CORE_SYLLABUS = {
    "计算机": [
        ("数据结构", ["线性表与栈队列", "树与二叉树", "图与最短路径", "查找与排序"]),
        ("计算机组成原理", ["数据表示", "存储系统", "指令系统", "CPU 与流水线"]),
        ("计算机网络", ["分层模型", "可靠传输", "路由与交换", "应用层协议"]),
        ("操作系统", ["进程与线程", "调度与同步", "内存管理", "文件系统"]),
        ("数据库", ["关系模型", "SQL 与范式", "事务与并发"]),
    ],
    "电子信息": [
        ("电路与模拟电子", ["电路分析", "二极管与三极管", "运算放大器", "反馈电路"]),
        ("数字电路", ["逻辑代数", "组合逻辑", "时序逻辑", "存储器"]),
        ("信号与系统", ["连续时间信号", "傅里叶变换", "拉普拉斯变换", "系统响应"]),
        ("通信原理", ["调制解调", "信道编码", "数字基带传输", "差错控制"]),
    ],
    "机械": [
        ("机械原理", ["机构运动简图", "平面连杆机构", "齿轮机构", "机械平衡"]),
        ("机械设计", ["零件强度", "螺纹连接", "轴与轴承", "齿轮设计"]),
        ("工程力学", ["静力学", "材料力学", "应力应变", "强度理论"]),
    ],
    "法学": [
        ("法理学", ["法的本体", "法的运行", "法治理论", "法与社会"]),
        ("民法", ["民事主体", "物权", "合同", "侵权责任"]),
        ("刑法", ["犯罪构成", "正当防卫", "共同犯罪", "刑罚体系"]),
        ("宪法与行政法", ["宪法基本原则", "公民权利", "行政行为", "行政复议"]),
    ],
    "经管": [
        ("微观经济学", ["供需与弹性", "消费者行为", "生产与成本", "市场结构"]),
        ("宏观经济学", ["国民收入", "财政政策", "货币政策", "经济增长"]),
        ("管理学", ["计划与组织", "领导与激励", "控制过程", "战略管理"]),
    ],
    "医学": [
        ("基础医学", ["人体解剖", "生理学", "生物化学", "病理学"]),
        ("临床医学", ["诊断学", "内科学", "外科学", "病例分析"]),
        ("医学综合", ["常见考点", "典型病例", "实验检查", "真题复盘"]),
    ],
    "其他专业": [
        ("专业基础", ["核心概念", "典型题型", "综合应用"]),
        ("真题专项", ["分题型练习", "错题复盘", "限时训练"]),
    ],
}


def _kaoyan_blocks(major: str) -> list[tuple]:
    """按专业返回它的全部可考科目：公共课 + 需要时的数学 + 专业课。"""
    blocks: list[tuple] = [
        ("政治", list(KAOYAN_PUBLIC_SYLLABUS["政治"])),
        ("英语", list(KAOYAN_PUBLIC_SYLLABUS["英语"])),
    ]
    if major in KAOYAN_MATH_MAJORS:
        blocks.append(("数学", list(KAOYAN_PUBLIC_SYLLABUS["数学"])))
    blocks.extend(KAOYAN_CORE_SYLLABUS.get(major) or KAOYAN_CORE_SYLLABUS["其他专业"])
    return blocks


MAJOR_SYLLABUS = {name: _kaoyan_blocks(name) for name in KAOYAN_CORE_SYLLABUS}
# 兼容旧调用方（旧数据里可能存在「通用」这个专业名）
MAJOR_SYLLABUS["通用"] = MAJOR_SYLLABUS["其他专业"]

# 任一板块的「外来子知识点」：模型把别的科目塞进当前板块时用来拦截。
FOREIGN_SUBTOPICS: dict[str, set[str]] = {}
for _major_name, _blocks in MAJOR_SYLLABUS.items():
    for _phase_name, _subs in _blocks:
        FOREIGN_SUBTOPICS.setdefault(_phase_name, set()).update(_subs)

CET_MODULES = {
    "四级": {
        "单词": ["高频核心词", "熟词僻义", "词组搭配", "同义替换"],
        "语法": ["时态与语态", "从句结构", "非谓语动词", "长难句拆解"],
        "听力": ["短篇新闻", "长对话", "数字与地点细节", "主旨与推断"],
        "阅读": ["选词填空", "长篇阅读匹配", "仔细阅读", "词义猜测"],
        "写作": ["三段式结构", "连接词与过渡", "高分句型", "常考话题模板"],
        "翻译": ["段落汉译英", "中国文化词汇", "长句拆分", "时态与语态"],
    },
    "六级": {
        "单词": ["六级高频词", "熟词僻义", "学术词组", "同义替换"],
        "语法": ["长难句拆解", "虚拟语气", "非谓语动词", "倒装与强调"],
        "听力": ["讲座与讲话", "长对话", "观点态度", "笔记填空"],
        "阅读": ["选词填空", "长篇阅读", "仔细阅读", "词义猜测"],
        "写作": ["议论文三段式", "应用文格式", "高级句式", "举例论证"],
        "翻译": ["中国文化", "社会发展", "长难句拆分", "词汇升级"],
    },
}

for _goal_name, _blocks in CET_MODULES.items():
    for _phase_name, _subs in _blocks.items():
        FOREIGN_SUBTOPICS.setdefault(_phase_name, set()).update(_subs)

RESOURCE_LABELS = {
    "course": "去课程", "practice": "去做题", "words": "去背词",
    "materials": "看资料", "mistakes": "看错题", "ai": "问 AI",
    "report": "看报告", "community": "去讨论",
}

GENERIC_SUBTOPICS = ["知识点梳理", "典型例题", "错题复盘"]


def _as_list(value) -> list[str]:
    """把表单里的多选框（数组或 JSON 字符串）统一成字符串列表。"""
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except Exception:
            value = [x for x in re.split(r"[,，、/]", value) if x.strip()]
    if not isinstance(value, (list, tuple)):
        return []
    return [str(x).strip() for x in value if str(x).strip()]


def syllabus_for(ctx: dict, constraints: dict | None = None) -> dict:
    """按「考试目标 → 专业 → 用户选的板块」拼骨架；没有这些输入才回退到课程章节。

    explicit=True 表示板块完全来自用户选择，课程目录不得带偏计划。
    """
    constraints = constraints or {}
    goal = str(constraints.get("goal") or "").strip()
    major = str(constraints.get("major") or "").strip()
    subjects = _as_list(constraints.get("subjects"))

    blocks: dict[str, list[str]] = {}
    key = None
    if goal in CET_MODULES:
        key = "CET4" if goal == "四级" else "CET6"
        blocks = CET_MODULES[goal]
    elif goal == "考研":
        major_key = major if major in MAJOR_SYLLABUS else "其他专业"
        blocks = {n: list(s) for n, s in MAJOR_SYLLABUS[major_key]}
        key = "KAOYAN_CS" if major_key == "计算机" else "KAOYAN_MAJOR"
        # 旧数据里可能存着不属于本专业的板块（如医学存了高等数学）：直接丢弃，
        # 绝不把未选科目带进计划。用户一个都没选时，只回退到本专业的科目。
        chosen = [s for s in subjects if s in blocks]
        if not chosen:
            chosen = list(blocks)
        phases = [{"name": s, "subtopics": list(blocks.get(s) or GENERIC_SUBTOPICS)[:5]}
                  for s in chosen[:8]]
        return {"subject": key, "phases": phases, "explicit": True,
                "goal": goal, "major": major, "major_key": major_key,
                "allowed_subjects": list(blocks)}
    if blocks:
        chosen = [s for s in subjects if s in blocks] or list(blocks)
        phases = [{"name": s, "subtopics": list(blocks.get(s) or GENERIC_SUBTOPICS)[:5]}
                  for s in chosen[:8]]
        return {"subject": key or "CUSTOM", "phases": phases, "explicit": True,
                "goal": goal, "major": major}

    priority = str(constraints.get("priority") or "")
    title = str((ctx.get("course_context") or {}).get("title") or "")
    source = ""
    key = None
    for words, k in SYLLABUS_KEYWORDS:
        if any(w.lower() in priority.lower() for w in words):
            key, source = k, "priority"
            break
    if not key:
        for words, k in SYLLABUS_KEYWORDS:
            if any(w.lower() in title.lower() for w in words):
                key, source = k, "title"
                break
    key = key or "CET4"
    skeleton = SUBJECT_SYLLABUS[key]
    by_name = {name: list(subs) for name, subs in skeleton}

    chapters = (ctx.get("course_context") or {}).get("chapters") or []
    phases, seen = [], set()
    for ch in chapters:
        clean = re.sub(r"^第[一二三四五六七八九十\d]+章\s*", "", str(ch)).strip()
        if not clean:
            continue
        matched = [name for name in by_name if name in clean or clean in name]
        if not matched and source == "priority":
            # 用户明确选了优先模块（如高等数学），课程章节（如四级听力）不应带偏
            continue
        if not matched and len(chapters) == 1:
            matched = [skeleton[0][0]]
        for name in (matched or [clean]):
            if name in seen:
                continue
            seen.add(name)
            phases.append({"name": name, "subtopics": by_name.get(name, GENERIC_SUBTOPICS)[:5]})
    if not phases:
        phases = [{"name": n, "subtopics": list(s)[:5]} for n, s in skeleton]
    return {"subject": key, "phases": phases[:4], "explicit": False,
            "goal": goal, "major": major}


def _guess_resource_type(phase: str, subtopic: str) -> str:
    text = f"{phase or ''}{subtopic or ''}"
    if any(k in text for k in ("词", "搭配", "替换")):
        return "words"
    if any(k in text for k in ("错题", "复盘", "归因")):
        return "mistakes"
    if any(k in text for k in ("练习", "习题", "真题", "演练", "限时")):
        return "practice"
    return "course"


def resource_url_for(rtype: str, course_id: int | None) -> str:
    """跳转地址由系统按类型生成，不信任模型返回值，避免乱跳。"""
    course = f"#/course/{course_id}" if course_id else "#/courses"
    return {
        "course": course, "practice": course,
        "words": "#/resources", "materials": "#/resources",
        "mistakes": "#/report", "report": "#/report",
        "ai": "#/ai", "community": "#/community",
    }.get(rtype, course)


def _suggest_amount(rtype: str, phase: str, subtopic: str, raw: str = "") -> str:
    """每日任务量是 AI 建议值，不是数据库统计事实；服务端兜底生成短句。"""
    text = str(raw or "").strip()
    if text and len(text) <= 24 and not any(
            w in text for w in ("完成率", "正确率", "学习时长", "%", "统计")):
        return text
    subject = f"{phase}{subtopic}"
    if any(k in subject for k in ("词", "搭配", "词汇")):
        return "20 个词 + 5 个搭配"
    if "语法" in subject:
        return "1 个语法点 + 10 分钟练习"
    if "听力" in subject:
        return "2 篇精听 + 对答案"
    if "阅读" in subject:
        return "2 篇阅读 + 生词整理"
    if any(k in subject for k in ("写作", "翻译", "作文")):
        return "1 篇 + 对照范文"
    return {
        "words": "20 个词 + 5 个搭配", "practice": "1 组练习（限时）",
        "course": "15 分钟精讲", "materials": "1 节资料", "mistakes": "3 道错题复盘",
        "ai": "向 AI 追问 2 个疑问", "report": "看 1 份学习报告",
        "community": "参与 1 次讨论",
    }.get(rtype, "15 分钟")


def _task_minutes(rtype: str) -> int:
    return {"words": 15, "practice": 20, "course": 20, "materials": 15,
            "mistakes": 15, "ai": 10, "report": 10, "community": 10}.get(rtype, 15)


MAX_PLAN_DAYS = 400          # 考试日期很远时的安全上限（约 13 个月，够覆盖常规备考）
REVIEW_EVERY = 7             # 每 7 天安排一次复盘日
STAGE_FOCUS = {
    "基础期": "打基础：知识点精讲 + 配套例题 + 教材梳理",
    "强化期": "强化提分：专项刷题 + 错题订正 + 强化串讲",
    "冲刺期": "冲刺：真题限时 + 错题复盘 + 高频考点速记",
    "考前冲刺": "考前最后一遍：错题与高频考点，不再开新知识",
}


def _exam_date_from(constraints: dict) -> date:
    """把用户填的考试日期解析成 date；没填/格式错时用 30 天后，过期则按今天算。"""
    raw = str(constraints.get("exam_date") or "").strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", raw)
    exam = None
    if m:
        try:
            exam = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            exam = None
    if exam is None:
        exam = date.today() + timedelta(days=30)
    if exam < date.today():
        exam = date.today()
    return exam


def _schedule_span(constraints: dict) -> tuple[date, date, int]:
    today = date.today()
    exam = _exam_date_from(constraints)
    total_days = max(1, min((exam - today).days + 1, MAX_PLAN_DAYS))
    return today, exam, total_days


def _stage_windows(total_days: int) -> list[dict]:
    """把「今天 → 考试日」切成基础 / 强化 / 冲刺三段，日期和天数都算清楚。"""
    if total_days <= 7:
        ratios = [("冲刺期", 1.0)]
    elif total_days <= 21:
        ratios = [("基础期", 0.45), ("强化期", 0.30), ("冲刺期", 0.25)]
    else:
        ratios = [("基础期", 0.45), ("强化期", 0.35), ("冲刺期", 0.20)]

    counts = [max(1, int(round(total_days * r))) for _, r in ratios]
    while sum(counts) > total_days:
        i = max(range(len(counts)), key=lambda x: counts[x])
        if counts[i] <= 1:
            break
        counts[i] -= 1
    while sum(counts) < total_days:
        i = max(range(len(counts)), key=lambda x: ratios[x][1])
        counts[i] += 1

    stages, cursor = [], 0
    base = date.today()
    for (name, _), days in zip(ratios, counts):
        start = base + timedelta(days=cursor)
        end = base + timedelta(days=cursor + days - 1)
        stages.append({
            "name": name, "days": days,
            "start_index": cursor, "end_index": cursor + days - 1,
            "start": start.isoformat(), "end": end.isoformat(),
            "focus": STAGE_FOCUS.get(name, ""),
        })
        cursor += days
    return stages


def _stage_for_day(stages: list[dict], day_index: int) -> dict:
    for st in stages:
        if st["start_index"] <= day_index <= st["end_index"]:
            return st
    return stages[-1] if stages else {"name": "冲刺期", "days": 1,
                                      "start_index": 0, "start": date.today().isoformat(),
                                      "focus": STAGE_FOCUS["冲刺期"]}


def _foreign_subtopics(phase: str) -> set[str]:
    out: set[str] = set()
    for name, subs in FOREIGN_SUBTOPICS.items():
        if name != phase:
            out |= subs
    return out


def _stage_action(stage_name: str, rtype: str) -> str:
    table = {
        "基础期": {"course": "基础精讲", "practice": "配套例题", "words": "词汇精讲",
                   "materials": "教材梳理", "mistakes": "错题订正"},
        "强化期": {"course": "强化串讲", "practice": "专项刷题", "words": "词汇强化",
                   "materials": "专题资料", "mistakes": "错题订正"},
        "冲刺期": {"course": "考点速记", "practice": "真题限时", "words": "高频词速记",
                   "materials": "考前速记", "mistakes": "错题复盘"},
        "考前冲刺": {"course": "高频考点", "practice": "最后自测", "words": "高频词速记",
                     "materials": "考试流程", "mistakes": "错题复盘"},
    }
    return table.get(stage_name, {}).get(rtype, "专项训练")


def _phase_course_ids(phases: list[dict], constraints: dict) -> dict[str, int | None]:
    """给每个板块找一门最匹配的站内课程；找不到就返回 None（跳 #/courses）。"""
    try:
        courses = _load_catalog_courses()
    except Exception:
        courses = []
    goal = str(constraints.get("goal") or "")
    major = str(constraints.get("major") or "")
    out: dict[str, int | None] = {}
    for p in phases:
        name = str(p.get("name") or "")
        if not name:
            continue
        try:
            matched = _match_courses(courses, goal, major, [name]) if courses else []
        except Exception:
            matched = []
        out[name] = matched[0]["id"] if matched else None
    return out


def expand_exam_schedule(phases: list[dict], constraints: dict,
                         ctx: dict) -> tuple[list[dict], list[dict], dict]:
    """按「今天 → 用户填的考试日期」把计划一天一天铺满。

    不再只排 4~7 天：周期多长就排多长，并按基础 / 强化 / 冲刺分段，
    每 7 天安排一次复盘日，考试前一天做最后一遍。任务标题、建议量、
    跳转地址全部由服务端生成，模型只提供板块 / 子知识点。
    """
    today = date.today()
    exam = _exam_date_from(constraints)
    total_days = max(1, min((exam - today).days + 1, MAX_PLAN_DAYS))

    try:
        cap = int(constraints.get("daily_minutes")
                  or (ctx.get("prefs") or {}).get("daily_minutes_cap") or 45)
    except (TypeError, ValueError):
        cap = 45
    cap = max(20, min(cap, 180))
    per_day = 3 if cap >= 90 else 2
    minutes = max(10, min(45, cap // per_day))

    clean_phases = []
    for p in phases:
        name = str(p.get("name") or "").strip()
        if not name:
            continue
        subs = [str(x).strip() for x in (p.get("subtopics") or []) if str(x).strip()]
        if not subs:
            subs = list(GENERIC_SUBTOPICS)
        clean_phases.append({"name": name, "subtopics": subs[:6]})
    if not clean_phases:
        return [], [], {"error": "没有可排的板块"}

    phase_names = [p["name"] for p in clean_phases]
    sub_pool = {p["name"]: list(p["subtopics"]) for p in clean_phases}
    sub_cursor = {name: 0 for name in phase_names}

    def take_sub(name: str) -> str:
        arr = sub_pool.get(name) or list(GENERIC_SUBTOPICS)
        value = arr[sub_cursor.get(name, 0) % len(arr)]
        sub_cursor[name] = sub_cursor.get(name, 0) + 1
        return value

    stages = _stage_windows(total_days)
    course_ids = _phase_course_ids(clean_phases, constraints)
    goal = str(constraints.get("goal") or "")
    major = str(constraints.get("major") or "")

    def make_task(day_index: int, stage_name: str, phase: str, subtopic: str,
                  rtype: str, title: str | None = None,
                  minutes_override: int | None = None) -> dict:
        if rtype not in RESOURCE_LABELS:
            rtype = _guess_resource_type(phase, subtopic)
        cid = course_ids.get(phase)
        action = _stage_action(stage_name, rtype)
        return {
            "date": (today + timedelta(days=day_index)).isoformat(),
            "day_index": day_index, "stage": stage_name,
            "title": (title or f"{phase}：{subtopic} · {action}")[:60],
            "description": f"阶段：{stage_name}｜板块：{phase} › {subtopic}",
            "amount": _suggest_amount(rtype, phase, subtopic),
            "minutes": int(minutes_override or minutes),
            "phase": phase, "subtopic": subtopic, "knowledge_point": subtopic,
            "resource_type": rtype,
            "resource_url": resource_url_for(rtype, cid),
            "resource_label": RESOURCE_LABELS[rtype],
            "course_id": cid,
            "reason": f"按考试日期 {exam.isoformat()} 把 {total_days} 天均匀铺满；"
                      f"目标：{goal or '未指定'}{(' · ' + major) if major else ''}",
        }

    tasks: list[dict] = []
    daily: list[dict] = []
    for i in range(total_days):
        d = today + timedelta(days=i)
        st = _stage_for_day(stages, i)
        stage_name = st["name"]
        day_tasks: list[dict] = []
        is_last = (i == total_days - 1)
        is_review = (not is_last and total_days > 10 and (i + 1) % REVIEW_EVERY == 0)

        if is_last:
            half = max(5, cap // 2)
            day_tasks.append(make_task(
                i, "考前冲刺", "考前冲刺", "错题与高频考点",
                "mistakes", title="考前最后一轮：错题与高频考点 · 错题复盘",
                minutes_override=half))
            day_tasks.append(make_task(
                i, "考前冲刺", "考前冲刺", "考试流程与时间分配",
                "materials", title="考试流程与时间分配 · 考前速记",
                minutes_override=max(5, cap - half)))
        elif is_review:
            half = max(5, cap // 2)
            day_tasks.append(make_task(
                i, stage_name, "阶段复盘", "错题复盘", "mistakes",
                title="本周错题复盘 · 错题归因 + 重做",
                minutes_override=half))
            phase = phase_names[(i * per_day) % len(phase_names)]
            sub = take_sub(phase)
            day_tasks.append(make_task(
                i, stage_name, phase, sub, "practice",
                title=f"{phase}：{sub} · 本周自测",
                minutes_override=max(5, cap - half)))
        else:
            for k in range(per_day):
                phase = phase_names[(i * per_day + k) % len(phase_names)]
                sub = take_sub(phase)
                rtype = _guess_resource_type(phase, sub)
                if stage_name in ("强化期", "冲刺期") and rtype == "course":
                    rtype = "practice"
                day_tasks.append(make_task(i, stage_name, phase, sub, rtype))

        for t in day_tasks:
            t["index"] = len(tasks)
            tasks.append(t)
        daily.append({
            "day_index": i, "date": d.isoformat(),
            "stage": stage_name,
            "stage_day": i - st["start_index"] + 1,
            "stage_days": st["days"],
            "total_days": total_days,
            "tasks": [dict(t) for t in day_tasks],
            "total_minutes": sum(int(t["minutes"]) for t in day_tasks),
            "phases": list(dict.fromkeys(t["phase"] for t in day_tasks)),
        })

    schedule = {
        "start_date": today.isoformat(), "exam_date": exam.isoformat(),
        "total_days": total_days, "daily_minutes": cap, "per_day": per_day,
        "stages": stages, "subjects": phase_names,
        "capped": (exam - today).days + 1 > MAX_PLAN_DAYS,
        "review_every": REVIEW_EVERY,
        "today_tasks": len(daily[0]["tasks"]) if daily else 0,
    }
    return tasks, daily, schedule


def _arrange_daily(tasks: list[dict], constraints: dict,
                   ctx: dict) -> tuple[list[dict], list[dict]]:
    """按天打包：同一天放不同板块的多条任务，且不超过用户设定的每日分钟上限。"""
    try:
        cap = int(constraints.get("daily_minutes")
                  or ctx["prefs"]["daily_minutes_cap"] or 45)
    except (TypeError, ValueError):
        cap = 45
    cap = max(15, min(cap, 180))

    groups: dict[str, list[dict]] = {}
    for t in tasks:
        groups.setdefault(t.get("phase") or "其他", []).append(t)
    ordered: list[dict] = []
    for idx in range(max((len(v) for v in groups.values()), default=0)):
        for g in groups.values():
            if idx < len(g):
                ordered.append(g[idx])

    days: list[list[dict]] = []
    cur: list[dict] = []
    used = 0
    for t in ordered:
        try:
            minutes = int(t.get("minutes") or 0)
        except (TypeError, ValueError):
            minutes = 0
        minutes = minutes or _task_minutes(t.get("resource_type", "course"))
        t["minutes"] = max(5, min(minutes, 60))
        if cur and used + t["minutes"] > cap:
            days.append(cur)
            cur, used = [], 0
        cur.append(t)
        used += t["minutes"]
    if cur:
        days.append(cur)

    daily: list[dict] = []
    base = date.today()
    for di, day in enumerate(days):
        d = (base + timedelta(days=di)).isoformat()
        for t in day:
            t["date"] = d
            t["day_index"] = di
        daily.append({
            "day_index": di, "date": d,
            "tasks": [dict(x) for x in day],
            "total_minutes": sum(x["minutes"] for x in day),
            "phases": list(dict.fromkeys(x.get("phase", "") for x in day)),
        })
    return ordered, daily


def _dedupe_task_dicts(tasks: list[dict]) -> list[dict]:
    """按「标题(去掉建议量)+子知识点+日期」去重。

    展开后的计划同一天不应出现两条一样的内容；不同日期重复（如每天背单词）
    是正常的，不能跨天合并。
    """
    out: list[dict] = []
    seen: set[str] = set()
    for t in tasks:
        if not isinstance(t, dict):
            continue
        title = re.sub(r"[（(][^）)]*[）)]|\s+", "", str(t.get("title") or ""))
        key = f"{title}|{str(t.get('subtopic') or '')}|{str(t.get('date') or '')}"
        if key in seen:
            continue
        seen.add(key)
        out.append(t)
    return out


def _clean_model_phases(raw_phases: list[dict], allowed: dict[str, list[str]],
                        explicit: bool) -> list[dict]:
    """只保留用户选中的板块；模型塞进来的数学 / 英语 / 计算机等一律丢弃。"""
    model_subs: dict[str, list[str]] = {}
    for p in raw_phases:
        name = str(p.get("name") or "").strip()
        if not name or (explicit and name not in allowed):
            continue
        subs = [str(x).strip() for x in (p.get("subtopics") or []) if str(x).strip()]
        if subs:
            model_subs.setdefault(name, []).extend(subs)

    if not explicit:
        # 没有明确的考试目标时沿用模型给的结构（旧行为），避免把演示库带偏。
        phases = []
        for name, subs in model_subs.items():
            phases.append({"name": name, "subtopics": subs[:6]})
        return phases or [{"name": n, "subtopics": list(s)[:6]} for n, s in allowed.items()]

    phases = []
    for name, default_subs in allowed.items():
        picked: list[str] = []
        foreign = _foreign_subtopics(name)
        for s in model_subs.get(name, []):
            # 模型有时把「高等数学」「阅读理解」塞进医学/法学板块：有归属的
            # 外来子知识点直接丢弃，不认识的（模型自拟）才保留。
            if s in foreign:
                continue
            if s not in picked:
                picked.append(s)
        for s in default_subs:
            if len(picked) >= 6:
                break
            if s not in picked:
                picked.append(s)
        phases.append({"name": name, "subtopics": picked[:6]})
    return phases


def normalize_plan(data: dict, ctx: dict, constraints: dict) -> dict:
    """把模型输出规整为「板块 → 子知识点 → 按考试日期铺满的每日任务」。

    两步：
      1) 板块只允许用户选中的科目（考研医学不会冒出数学/英语阅读/计算机）；
      2) 排期不再只排 4~7 天，而是从今天一直排到用户填的考试日期，
         按基础 / 强化 / 冲刺分段，每 7 天一次复盘，考试前一天收尾。
    """
    data = data if isinstance(data, dict) else {}
    if data.get("_ai_schedule_v2"):
        return data

    skeleton = syllabus_for(ctx, constraints)
    allowed = {p["name"]: list(p["subtopics"]) for p in skeleton["phases"]}
    explicit = bool(skeleton.get("explicit"))
    raw_phases = [p for p in (data.get("phases") or []) if isinstance(p, dict)]
    # 模型在 tasks 里写的子知识点也并进来：只接受归属于该板块的，别的科目丢弃。
    for t in (data.get("tasks") or []):
        if not isinstance(t, dict):
            continue
        phase = str(t.get("phase") or "").strip()
        sub = str(t.get("subtopic") or t.get("knowledge_point") or "").strip()
        if not phase or not sub:
            continue
        if explicit and phase not in allowed:
            continue
        if sub not in _foreign_subtopics(phase):
            raw_phases.append({"name": phase, "subtopics": [sub]})
    phases = _clean_model_phases(raw_phases, allowed, explicit)
    if not phases:
        phases = [{"name": n, "subtopics": list(s)[:6]} for n, s in allowed.items()]

    # 模型给的 tasks 只用来补充子知识点（在 _clean_model_phases 里已合并），
    # 真正的每日任务由 expand_exam_schedule 按考试日期生成，避免模型只排几天。
    tasks, daily, schedule = expand_exam_schedule(phases, constraints, ctx)
    if not tasks:
        phases = [{"name": n, "subtopics": list(s)[:6]} for n, s in allowed.items()]
        tasks, daily, schedule = expand_exam_schedule(phases, constraints, ctx)

    if not str(data.get("title") or "").strip():
        target = "·".join(x for x in (str(constraints.get("goal") or ""),
                                      str(constraints.get("major") or "")) if x)
        data["title"] = (f"{constraints.get('plan_mode') or '夯实基础'}"
                         f"{('·' + target) if target else ''}"
                         f"·{schedule.get('total_days', 1)}天计划")
    # 诊断只谈本次选的科目：模型可能根据演示库的旧薄弱点（听力/高数等）
    # 写出未选科目，对医学用户会造成「怎么还有英语/数学」的误解，直接丢掉。
    diag = str(data.get("diagnosis") or "").strip()
    if explicit and (constraints.get("goal") or constraints.get("subjects")):
        blocked = ("数学", "高数", "英语", "听力", "计算机", "四级", "六级",
                   "数据结构", "408", "线代", "概率论")
        if any(w in diag for w in blocked):
            diag = ""
    if explicit:
        scope = (f"本次只按你选的科目（{'、'.join(schedule.get('subjects') or [])}）"
                 f"排 {schedule.get('total_days')} 天；未选科目不会出现在计划里。")
        data["diagnosis"] = (scope + (" " + diag if diag else "")).strip()
    elif not diag:
        data["diagnosis"] = (
            f"按你的考试日期 {schedule.get('exam_date')} 排了 {schedule.get('total_days')} 天；"
            f"只包含你选的板块：{'、'.join(schedule.get('subjects') or [])}。")

    data.update({
        "phases": phases, "tasks": tasks, "daily": daily,
        "stages": schedule.get("stages") or [], "schedule": schedule,
        "syllabus_subject": skeleton["subject"], "_ai_schedule_v2": True,
    })
    return data


def skeleton_by_name(skeleton: dict, name: str) -> list[str]:
    for p in skeleton["phases"]:
        if p["name"] == name:
            return p["subtopics"]
    return GENERIC_SUBTOPICS


def build_plan_prompt(ctx: dict, constraints: dict) -> dict[str, str]:
    syllabus = syllabus_for(ctx, constraints)
    allowed_subjects = [p["name"] for p in syllabus.get("phases") or []]
    subject_set = set(allowed_subjects)

    # 课程目录只保留与本专业板块相关的章节；无关课程（如医学用户的四级课 /
    # 高数课）不进入 Prompt，避免模型被带偏。
    chapters = list((ctx.get("course_context") or {}).get("chapters") or [])
    if allowed_subjects and (constraints.get("goal") or constraints.get("subjects")):
        chapters = [ch for ch in chapters
                    if any(name in str(ch) for name in allowed_subjects)] or []
    today, exam_d, total_days = _schedule_span(constraints)
    exam = exam_d.isoformat()
    return {
        "system": f"你是学习规划师。必须依据学习记录、测验情况与薄弱点排计划。\n{HARD_RULES}",
        "user": f"【考试目标】{constraints.get('goal') or '未指定'}；"
                f"【目标专业】{constraints.get('major') or '未指定'}；"
                f"【只能使用的板块】{json.dumps(allowed_subjects, ensure_ascii=False)}\n"
                f"【用户意愿】{json.dumps(constraints, ensure_ascii=False)}\n"
                f"【用户画像】{json.dumps(ctx['profile'], ensure_ascii=False)}\n"
                f"【偏好约束】每日上限 {ctx['prefs']['daily_minutes_cap']} 分钟；"
                f"避免新增任务：{ctx['prefs']['avoid_new_tasks']}\n"
                f"【计划周期】{today.isoformat()} → {exam}，共 {total_days} 天。"
                f"系统会按这段周期逐日铺满，不要只排几天。\n"
                f"【相关课程目录】{json.dumps(chapters, ensure_ascii=False)}\n"
                f"【板块拆解参考】{json.dumps(syllabus, ensure_ascii=False)}\n"
                f"【统计事实】{json.dumps(ctx['stats'], ensure_ascii=False)}\n\n"
                "硬规则（最重要）：phases 的 name 只能从【只能使用的板块】里取，一个都不能多、"
                "不能少；禁止出现未选科目（例如用户选医学，绝不能出现数学、英语阅读、"
                "计算机、数据结构、四级听力）。每个板块的 subtopics 列具体子知识点"
                "（如人体解剖、生理学、三段式结构），不得只写「学基础医学」这种笼统说法。\n"
                "tasks 是「任务模板」，每条只攻一个子知识点，标题写「子知识点 + 具体动作」；"
                "薄弱点优先；已掌握内容只做保持性复习；按 3:1 安排新学与回顾。"
                "不要填写 date（系统会按 {exam} 自动铺满 {total_days} 天）。\n"
                "每条任务必须给 amount（建议量，如「20 个词」「1 组练习」「1 个考点 + 10 题」）"
                "和 minutes（预计分钟，10~40 的整数）；同一天所有任务的 minutes 之和"
                "不要超过用户设定的每日分钟上限。\n"
                "每条任务带 phase / subtopic / resource_type（course|practice|words|materials|mistakes|ai|report），"
                "resource_url 留空由系统按类型填写，不要自己编网址。"
                "amount/minutes 是 AI 建议量，不是数据库统计事实；除此之外描述中不得出现统计数值。\n"
                "输出限制（重要）：phases 2~8 个、覆盖【只能使用的板块】；每板块 subtopics 3~6 个；"
                "tasks 给 8~16 条任务模板，覆盖所有板块；每条 description 不超过 25 字；"
                "不要输出任何解释文字，否则响应过慢会被判超时。\n"
                '输出 JSON：{"title":"","diagnosis":"","phases":['
                '{"name":"","goal":"","subtopics":[]}],"tasks":['
                '{"title":"","description":"","amount":"","minutes":15,"course_id":0,'
                '"knowledge_point":"","phase":"","subtopic":"","resource_type":"","reason":""}]}',
    }


def build_grading_prompt(ctx: dict, payload: dict) -> dict[str, str]:
    return {
        "system": f"你是编程作业阅卷助手。评分标准由题目给定，用户偏好只影响讲解方式，不得影响分数。\n{HARD_RULES}",
        "user": f"【rubric】{json.dumps(payload.get('rubric', {}), ensure_ascii=False)}\n"
                f"【反馈侧重】{ctx['prefs']['grading_focus']}；【反馈详略】{ctx['prefs']['feedback_depth']}\n"
                f"【学生代码】\n{payload.get('code', '')}\n【语言】{payload.get('language', 'python')}\n"
                f"【历史薄弱点】{json.dumps(ctx['profile']['weak_points'], ensure_ascii=False)}\n\n"
                "逐项按 rubric 打分并给出可执行修改建议，指出问题所在行；不直接重写整段代码。\n"
                '输出 JSON：{"score":0,"max_score":100,"dimensions":[{"name":"","score":0,"comment":""}],'
                '"issues":[{"line":0,"type":"","severity":"","message":""}],'
                '"suggestions":[],"knowledge_points":[{"name":"","correct":false}],"summary":""}',
    }


def build_report_prompt(ctx: dict, stats: dict, period: str) -> dict[str, str]:
    return {
        "system": f"你是学习分析助手。统计数据由系统给出，禁止推算或编造任何数值。\n{HARD_RULES}",
        "user": f"【周期】{period}；【视角】{ctx['prefs']['report_view']}\n"
                f"【统计数据】{json.dumps(stats, ensure_ascii=False)}\n"
                f"【用户画像】{json.dumps(ctx['profile'], ensure_ascii=False)}\n\n"
                "结构：概览 → 进度与时长 → 薄弱点分析（每条附数据依据）→ 亮点 → 下周建议。\n"
                '输出 JSON：{"period":"","overview":"","metrics":{},'
                '"weak_points":[{"name":"","evidence":"","trend":""}],'
                '"highlights":[],"next_week_plan":[],"advice":""}',
    }


def build_adjustment_prompt(stats: dict, tasks: list[dict], prefs: dict) -> dict[str, str]:
    return {
        "system": f"你是学习计划调整助手。只做任务排布与文案，不计算任何数值。\n{HARD_RULES}\n"
                  "每条 adjustment 必须引用【统计事实】中的一个具体 metric 作为 evidence，"
                  "evidence.metric 只能用这些名字：total_study_minutes / avg_progress / "
                  "completion_rate / active_days / avg_daily_minutes / homework_avg_score / "
                  "planned_tasks / done_tasks / course_count / accuracy，不要带路径前缀；"
                  "不得输出统计中不存在的数值；证据不足则输出空 items 并说明原因。"
                  "必须给出 2~3 条建议（统计事实足够时不要输出空 items）。"
                  "只允许使用 plan_tasks 现有字段：title / description / due_date / status / course_id。",
        "user": f"【统计事实】{json.dumps(stats, ensure_ascii=False)}\n"
                f"【当前计划任务】{json.dumps(tasks, ensure_ascii=False)}\n"
                f"【用户偏好】每日上限 {prefs.get('daily_minutes_cap')} 分钟；"
                f"避免新增任务：{prefs.get('avoid_new_tasks')}\n\n"
                "输出限制（重要）：items 最多 3 条，每条 reason 不超过 30 字，"
                "evidence.value 必须原样取自【统计事实】，不要输出解释文字，否则响应过慢会被判超时。\n"
                '输出 JSON：{"summary":"","items":[{"action":"insert|modify|move|delete",'
                '"task_id":0,"field":"","from":0,"to":0,"task":{},"reason":"",'
                '"evidence":{"table":"","metric":"","value":0}}]}',
    }


# ---------------------------------------------------------------------------
# 5. 模型层：【预留位 ①】可插拔；无 Key 自动规则兜底
# ---------------------------------------------------------------------------

class LLMClient:
    """【预留位 ①】任何 OpenAI 兼容端点均可；换成自家模型只需实现 complete()。"""

    def complete(self, system: str, user: str) -> str:
        raise NotImplementedError


class OpenAICompatibleClient(LLMClient):
    def __init__(self, model: str | None = None):
        if not AI_LLM_API_KEY:
            raise RuntimeError("未设置 AI_LLM_API_KEY，将自动使用规则兜底")
        self.base = AI_LLM_BASE_URL.rstrip("/")
        self.key = AI_LLM_API_KEY
        # 网页弹窗可按次选模型；不在白名单里就忽略，仍用服务端默认
        self.model = model if model in AVAILABLE_MODELS else AI_LLM_MODEL

    def complete(self, system: str, user: str) -> str:
        import urllib.request
        payload = json.dumps({
            "model": self.model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "temperature": 0.3,
            "response_format": {"type": "json_object"},
        }).encode("utf-8")
        req = urllib.request.Request(
            self.base + "/chat/completions", data=payload,
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.key}"})
        with urllib.request.urlopen(req, timeout=AI_LLM_TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"]


def get_llm_client(model: str | None = None) -> LLMClient | None:
    try:
        return OpenAICompatibleClient(model)
    except RuntimeError:
        return None


def log_call(store: Store, user_id: int, module: str, model: str,
             latency_ms: int, ok: bool, note: str = "") -> None:
    store.execute(
        "INSERT INTO ai_call_log (user_id,module,prompt_version,model,latency_ms,ok,note,created_at) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (user_id, module, PROMPT_VERSION, model, latency_ms, 1 if ok else 0,
         note[:200], store.now()))


def generate_json(store: Store, user_id: int, module: str, prompt: dict[str, str],
                  fallback, validator=None, model: str | None = None) -> dict:
    """有 Key 走真实模型，失败/无 Key 走规则兜底；两种路径都记日志、都做校验。

    model 由网页弹窗传入（白名单校验），不传就用服务端默认模型。
    """
    t0 = time.time()
    model_used = "rule-based-fallback"
    data, note = None, "未配置大模型，使用规则兜底"
    client = get_llm_client(model)
    if client:
        model_used = client.model
        try:
            raw = client.complete(prompt["system"], prompt["user"])
            m = re.search(r"\{[\s\S]*\}", raw)
            data = json.loads(m.group(0)) if m else None
            note = "真实模型返回"
        except Exception as exc:
            note = f"模型调用失败，降级规则兜底：{exc}"
    if data is None:
        data = fallback()
    if validator:
        data = validator(data)
    log_call(store, user_id, module, model_used, int((time.time() - t0) * 1000),
             bool(data), note)
    return data


def validate_adjustments(stats: dict, data: dict) -> dict:
    """evidence 必须指向真实存在的指标且数值一致，否则丢弃该条（防幻觉）。"""
    known = {k: v for k, v in stats.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}
    acc_values = [w["accuracy"] for w in stats["weak_points"]]
    kept = []
    for item in data.get("items", []):
        ev = item.get("evidence") or {}
        metric, value = ev.get("metric"), ev.get("value")
        # 模型常写成 weak_points.accuracy 这类路径名，统一取末段；数值仍严格比对，
        # 这一步只是命名归一化，不放宽任何防幻觉约束
        if isinstance(metric, str) and "." in metric:
            metric = metric.rsplit(".", 1)[-1]
            ev["metric"] = metric
        if metric not in ALLOWED_METRICS or value is None:
            continue
        try:
            if metric == "accuracy":
                ok = any(abs(float(a) - float(value)) <= 0.02 for a in acc_values)
            else:
                ok = metric in known and abs(float(known[metric]) - float(value)) <= 0.02
        except (TypeError, ValueError):
            ok = False
        if ok:
            kept.append(item)
    data["items"] = kept
    return data


# ---------------------------------------------------------------------------
# 6. 规则兜底：无 API Key 时也能产出结构一致、数值真实的结果
# ---------------------------------------------------------------------------

def _fallback_chat(ctx: dict, messages: list[dict]) -> dict:
    """未配置大模型时的规则兜底答疑。

    仍坚持「不编造」：所有知识点名称、章节、课时、正确率都取自真实数据库，
    只把学习动作与讲解骨架用模板组织；配置 AI_LLM_API_KEY 后由模型撰写正文。
    """
    q = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
    style = ctx["prefs"]["answer_style"]
    prof, course, stats = ctx["profile"], ctx["course_context"], ctx["stats"]
    chapters = course.get("chapters") or ["（课程目录为空）"]
    lessons = []
    for ch in course.get("outline") or []:
        for lesson in ch.get("lessons") or []:
            if lesson.get("title"):
                lessons.append((ch.get("title", ""), lesson["title"]))
    weak = prof["weak_points"] or []
    focus = weak[0] if weak else None

    # 规则匹配：从问题中命中真实存在的知识点 / 章节，不生成新知识
    # 章节关键词取自课程目录本身（如「第一章 听力」→「听力」），匹配不到不硬指归属
    keys = []
    for c in chapters:
        tail = c.split("章", 1)[-1].strip()
        for tok in tail.replace("与", "/").split("/"):
            if len(tok.strip()) >= 2:
                keys.append((tok.strip(), c))
    hit_chapter = next((c for tok, c in keys if tok in q), "课程目录")
    hit_kp = next((w for w in weak if any(
        len(t.strip()) > 1 and t.strip() in q
        for t in w["name"].replace("／", "/").split("/"))), focus)
    pool = [t for ch, t in lessons if ch == hit_chapter] or [t for _, t in lessons]
    lesson1 = pool[0] if pool else "课程目录中的对应课时"
    lesson2 = pool[1] if len(pool) > 1 else lesson1

    weak_text = "、".join(
        f"{w['name']}（正确率 {w['accuracy']:.0%}，{w['attempts']} 题）" for w in weak[:3]
    ) or "本周暂无低于 50% 的知识点"
    kp_name = hit_kp["name"] if hit_kp else (chapters[0] if chapters else "本章")
    facts = (f"依据（数据库聚合）：{prof['data_range']} 学习 {prof['study_minutes_7d']} 分钟、"
             f"计划完成率 {prof['completion_rate']:.0%}、作业均分 "
             f"{stats.get('homework_avg_score') if stats.get('homework_avg_score') is not None else '暂无'}")

    target = (f"正确率 {hit_kp['accuracy']:.0%}（{hit_kp['attempts']} 题）"
              if hit_kp else "本周暂无低于 50% 的记录")

    if style == "简洁速答":
        answer = f"先集中处理「{kp_name}」——这是你本周正确率最低的知识点。"
        steps = [
            {"title": "回看资源", "content": f"《{course['title']}》→「{lesson1}」。\n你的真实记录：{target}。"},
            {"title": "配套练习", "content": f"完成「{lesson2}」的练习，错题按知识点归类。"},
        ]
    elif style == "深度拓展":
        answer = (f"「{kp_name}」属于「{hit_chapter}」，与你本周的薄弱记录 {target} 直接相关，"
                  f"建议按「知识网络 → 资源 → 验证」三步推进。")
        steps = [
            {"title": "知识网络", "content": f"课程现有章节：{' / '.join(chapters[:3])}。\n本问匹配章节：「{hit_chapter}」。"},
            {"title": "可迁移资源", "content": "、".join(t for _, t in lessons[:3]) or "（暂无课时资源）"},
            {"title": "延伸验证", "content": f"把「{kp_name}」放进新题型再测一次。\n若正确率仍低于 50%，系统会触发计划重排，但不会自动生效，需你确认。"},
        ]
    else:  # 详细拆解（薄弱生默认档）
        answer = (f"「{q}」建议先定位到《{course['title']}》的「{hit_chapter}」，"
                  f"再按下面三步补前置知识、练习、验证。")
        steps = [
            {"title": "定位与前置知识",
             "content": f"参考章节「{hit_chapter}」，对应课时「{lesson1}」。\n你的真实记录：{target}。\n本周薄弱点：{weak_text}。"},
            {"title": "整理适用条件",
             "content": f"把「{kp_name}」的适用条件与易错点单独整理成一条笔记，不要只抄结论。"},
            {"title": "练习并归类错题",
             "content": f"完成「{lesson2}」配套练习，做错的题按知识点归类。"},
            {"title": "小测验证",
             "content": "正确率过 70% 后再进入下一章，否则系统会提示你调整学习计划。"},
        ]

    return {
        "answer": answer,
        "steps": steps,
        "key_points": [f"{w['name']}（正确率 {w['accuracy']:.0%}，{w['attempts']} 题）"
                       for w in weak[:2]] or chapters[:2],
        "common_mistakes": [f"只改答案不归类错题，会让「{kp_name}」反复失分。"],
        "extensions": [t for _, t in lessons[:3]] + ["自测：换一道同知识点的题，限时独立完成。"],
        "related_chapter": hit_chapter,
        "scope_note": (f"本题不在《{course['title']}》大纲内，建议查阅对应教材章节。"
                       if hit_chapter == "课程目录" else ""),
        "offline": True,
    }


def _fallback_plan(ctx: dict, constraints: dict) -> dict:
    """规则兜底也按「板块 → 子知识点」排，断网也能演示层级化计划。"""
    syllabus = syllabus_for(ctx, constraints)
    phases = syllabus["phases"]
    weak = ctx["profile"]["weak_points"]
    cap = ctx["prefs"]["daily_minutes_cap"] or constraints.get("daily_minutes") or 30
    today = date.today()
    # 板块轮询：每个板块各取一个子知识点，避免 6 条任务全挤在「听力」
    groups = [[(p["name"], s) for s in p["subtopics"]] for p in phases]
    flat = []
    for idx in range(max((len(g) for g in groups), default=0)):
        for g in groups:
            if idx < len(g):
                flat.append(g[idx])
    weak_names = [w["name"] for w in weak[:2]]
    flat.sort(key=lambda ps: any(w in ps[1] or ps[1] in w for w in weak_names), reverse=True)
    # 兜底也按「一天多板块」打包：每条约 15~20 分钟，由 _arrange_daily 按 cap 分配
    tasks = []
    for phase, sub in flat[:12]:
        rtype = _guess_resource_type(phase, sub)
        tasks.append({
            "title": f"{sub} · 专项突破",
            "description": f"按板块拆解学习；每次不超过 {cap} 分钟",
            "amount": _suggest_amount(rtype, phase, sub),
            "minutes": _task_minutes(rtype),
            "course_id": ctx["course_context"]["course_id"],
            "knowledge_point": sub, "phase": phase, "subtopic": sub,
            "resource_type": rtype,
            "reason": "数据库薄弱点优先" if weak else "课程章节拆解",
        })
    target = "·".join(x for x in (constraints.get("goal"), constraints.get("major")) if x)
    data = {
        "title": f"{constraints.get('plan_mode') or '夯实基础'}"
                 f"{('·' + target) if target else ''}·板块拆解计划",
        "diagnosis": f"依据 {ctx['profile']['data_range']} 的真实记录生成："
                     f"完成率 {ctx['profile']['completion_rate']:.0%}，"
                     f"薄弱点 {len(weak)} 个；按 {len(phases)} 个板块逐项拆解。",
        "phases": phases, "tasks": tasks, "offline": True,
    }
    return normalize_plan(data, ctx, constraints)


def _fallback_grade(payload: dict) -> dict:
    code = payload.get("code", "") or ""
    rubric = payload.get("rubric", {}) or {}
    max_score = float(rubric.get("max_score", 100))
    lines = [l for l in code.splitlines() if l.strip()]
    score = max_score * 0.6
    issues, suggestions = [], []
    if len(lines) < 5:
        score -= 15
        issues.append({"line": 1, "type": "完整性", "severity": "high",
                       "message": "代码过短，可能未实现题目要求的完整逻辑"})
        suggestions.append("按题目要求补齐主流程与边界处理")
    if "range(" in code and ("<=" not in code and "<" not in code):
        issues.append({"line": 0, "type": "边界", "severity": "medium",
                       "message": "循环边界需核对是否漏掉最后一个元素"})
    if not any(k in code for k in ("if ", "try:", "assert")):
        suggestions.append("补充输入校验或异常处理")
    return {"score": round(max(0, score), 1), "max_score": max_score,
            "dimensions": [{"name": "规则静态检查", "score": round(max(0, score), 1),
                            "comment": "离线规则评分，非模型评分"}],
            "issues": issues, "suggestions": suggestions,
            "knowledge_points": [], "summary": "【离线兜底】规则静态检查；配置大模型后按 rubric 逐项评分。",
            "offline": True}


def _fallback_report(ctx: dict, stats: dict, period: str) -> dict:
    weak = [{"name": w["name"],
             "evidence": f"ai_quiz_record：{w['attempts']} 题，正确率 {w['accuracy']:.0%}",
             "trend": "需重点补练"} for w in stats["weak_points"]]
    return {
        "period": period,
        "overview": f"{stats['start']}~{stats['end']} 共学习 {stats['total_study_minutes']} 分钟，"
                    f"覆盖 {stats['course_count']} 门课程，任务完成率 {stats['completion_rate']:.0%}。",
        "metrics": {"total_study_minutes": stats["total_study_minutes"],
                    "avg_progress": stats["avg_progress"],
                    "completion_rate": stats["completion_rate"]},
        "weak_points": weak,
        "highlights": [f"活跃 {stats['active_days']} 天"] if stats["active_days"] else [],
        "next_week_plan": [f"补练：{w['name']}" for w in stats["weak_points"][:3]],
        "advice": "以上数值均由 learning_progress / plan_tasks / ai_quiz_record 聚合，未经模型推算。",
        "offline": True,
    }


def _fallback_adjustments(stats: dict, tasks: list[dict], ctx: dict) -> dict:
    items = []
    pending = [t for t in tasks if t["status"] != "done"]
    prefs = ctx["prefs"]
    if not prefs["avoid_new_tasks"]:
        for w in stats["weak_points"]:
            items.append({
                "action": "insert", "task_id": 0,
                "task": {"title": f"{w['name']} 基础补练",
                         "description": "依据测验正确率自动插入；每次 25 分钟以内",
                         "due_date": (date.today() + timedelta(days=1)).isoformat(),
                         "course_id": ctx["course_context"]["course_id"]},
                "reason": f"该知识点测验正确率 {w['accuracy']:.0%}（{w['attempts']} 题），低于 50% 阈值",
                "evidence": {"table": "ai_quiz_record", "metric": "accuracy",
                             "value": w["accuracy"]}})
    if pending and stats["completion_rate"] < 0.5:
        t = pending[-1]
        items.append({
            "action": "move", "task_id": t["id"], "field": "due_date",
            "from": t.get("due_date"), "to": (date.today() + timedelta(days=3)).isoformat(),
            "reason": f"计划完成率仅 {stats['completion_rate']:.0%}，未完成任务后移 3 天",
            "evidence": {"table": "plan_tasks", "metric": "completion_rate",
                         "value": stats["completion_rate"]}})
    if stats["avg_daily_minutes"] < 20 and pending:
        t = pending[0]
        items.append({
            "action": "modify", "task_id": t["id"], "field": "description",
            "from": "", "to": "拆成 2 次完成，每次 15 分钟（按真实日均时长下调）",
            "reason": f"日均学习 {stats['avg_daily_minutes']} 分钟，原任务量偏大",
            "evidence": {"table": "learning_progress", "metric": "avg_daily_minutes",
                         "value": stats["avg_daily_minutes"]}})
    return {"summary": f"依据 {stats['start']}~{stats['end']} 真实记录生成："
                       f"完成率 {stats['completion_rate']:.0%}，学习 {stats['total_study_minutes']} 分钟，"
                       f"薄弱点 {len(stats['weak_points'])} 个。",
            "items": items, "offline": True}


# ---------------------------------------------------------------------------
# 7. 业务入口（【预留位 ④】后端同学可直接挂到 FastAPI 路由）
# ---------------------------------------------------------------------------

def run_chat(store: Store, user_id: int, messages: list[dict],
             course_id: int | None = None, style: str | None = None,
             model: str | None = None) -> dict:
    stats = build_stats(store, user_id, "week")
    ctx = build_context(store, user_id, stats, course_id, style)
    p = build_qa_prompt(ctx, messages)
    data = generate_json(store, user_id, "chat", p,
                         lambda: _fallback_chat(ctx, messages), model=model)
    data = normalize_chat(data)
    prof = ctx["profile"]
    data.update({"style": ctx["prefs"]["answer_style"],
                 "style_source": ctx["prefs"]["answer_style_source"],
                 "data_range": stats["start"] + "~" + stats["end"],
                 "facts": f"{prof['data_range']} 学习 {int(round(float(prof['study_minutes_7d'])))} 分钟、"
                          f"计划完成率 {prof['completion_rate']:.0%}"})
    return data


# ---------------------------------------------------------------------------
# 3.1 答疑可读性：结构化归一 + 作业帮式纯文本排版
#     call_ai() 只接受纯文本，所以这里保证「不注入任何前端脚本也能读」；
#     富文本卡片由 deploy/ai_answer_ui.js 在网页端二次渲染。
# ---------------------------------------------------------------------------

CHAT_SECTIONS = (("核心知识点", "key_points"), ("易错提醒", "common_mistakes"),
                 ("知识点拓展", "extensions"))


def _clean_text(s) -> str:
    """去掉模型偶尔带回的 Markdown / 【】 记号，避免再出现一堵墙。"""
    s = str(s if s is not None else "").strip()
    s = re.sub(r"[*#`|]+", "", s)
    s = re.sub(r"【([^】]{1,14})】", r"\1：", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()


def _as_list(v) -> list[str]:
    if isinstance(v, str):
        v = [v]
    out = []
    for x in v or []:
        t = _clean_text(x)
        if t:
            out.append(t)
    return out


def _short_lines(s, limit: int = 64) -> list[str]:
    """长句按句号/分号拆成短行，公式行保持独立，模拟作业帮的行距。"""
    out = []
    for raw in str(s or "").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        if len(raw) <= limit:
            out.append(raw)
            continue
        buf = ""
        for sent in re.findall(r"[^。；！？]*[。；！？]|[^。；！？]+", raw):
            sent = sent.strip()
            if not sent:
                continue
            if buf and len(buf) + len(sent) > limit:
                out.append(buf)
                buf = sent
            else:
                buf += sent
        if buf:
            out.append(buf)
    return out


def normalize_chat(data: dict) -> dict:
    """统一答疑字段：兼容模型偶尔返回旧 Schema（只有一个大段 answer）。"""
    d = dict(data or {})
    raw = str(d.get("answer") or "")
    steps = []
    for it in d.get("steps") or []:
        if isinstance(it, dict):
            title = _clean_text(it.get("title"))
            content = _clean_text(it.get("content") or it.get("text"))
            if title or content:
                steps.append({"title": title, "content": content})
        elif isinstance(it, str) and it.strip():
            steps.append({"title": "", "content": _clean_text(it)})
    # 兜底：模型仍写成【标题】正文… 时，按标记拆成分步，不再挤成一段
    if not steps and "【" in raw:
        segs = re.split(r"【([^】]{1,14})】", raw)
        head = _clean_text(segs[0])
        for i in range(1, len(segs), 2):
            content = _clean_text(segs[i + 1] if i + 1 < len(segs) else "")
            if content:
                steps.append({"title": _clean_text(segs[i]), "content": content})
        raw = head
    return {
        "answer": _clean_text(raw) or "（模型未返回结论，请重试）",
        "steps": steps,
        "key_points": _as_list(d.get("key_points")),
        "common_mistakes": _as_list(d.get("common_mistakes")),
        "extensions": _as_list(d.get("extensions")),
        "related_chapter": _clean_text(d.get("related_chapter")),
        "scope_note": _clean_text(d.get("scope_note")),
        "offline": bool(d.get("offline")),
        # 元信息原样透传，供页脚展示
        **{k: d[k] for k in ("style", "style_source", "data_range", "facts", "model")
           if k in d},
    }


def render_chat_text(data: dict) -> str:
    """渲染成「答案 / 解析 / 知识点」分节、带空行与编号步骤的可读纯文本。

    这是对齐 ai.py:call_ai() 的纯文本契约；网页端注入脚本会把这些分节
    进一步渲染成作业帮式卡片，但即使没有脚本也绝不会退回成一堵墙。
    """
    d = data if "steps" in data else normalize_chat(data)
    lines: list[str] = ["答案"]
    lines += _short_lines(d.get("answer", "")) or ["（暂无结论）"]

    steps = d.get("steps") or []
    if steps:
        lines += ["", "解析"]
        for i, st in enumerate(steps, 1):
            lines.append(f"{i}  {st.get('title') or '要点'}")
            for ln in _short_lines(st.get("content", "")):
                lines.append("   " + ln)
            lines.append("")

    for header, key in CHAT_SECTIONS:
        items = d.get(key) or []
        if items:
            lines += [header]
            lines += ["· " + x for x in items]
            lines += [""]

    # 页脚只保留一句核实提示；画像数值、模型名、区间等元信息不再堆在答案里，
    # 需要时可从结构化 data / _meta 里取，正文只留对读者有用的内容。
    lines += ["AI 生成内容请结合教材核实。"]
    return "\n".join(lines)


def run_plan_generate(store: Store, user_id: int, constraints: dict,
                      course_id: int | None = None, model: str | None = None,
                      persist: bool = True) -> dict:
    """用户先给意愿（数据库观测不到的主观真值），AI 依据真实数据自动生成初版。

    persist=False 供网页「首次进入学习计划」弹窗使用：只生成预览，不写
    study_plans / plan_tasks，用户点「采纳」后由 run_onboard_decide 才落库。
    这样「自动生成 ≠ 强制生效」，选「否 / 保留原计划」时数据库计划表零改动。
    """
    model = model if model in AVAILABLE_MODELS else None
    subjects = json.dumps(_as_list(constraints.get("subjects")), ensure_ascii=False)
    store.execute(
        "INSERT INTO ai_plan_constraint "
        "(user_id,plan_mode,daily_minutes,exam_date,priority,goal,major,subjects,updated_at) "
        "VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET "
        "plan_mode=excluded.plan_mode,daily_minutes=excluded.daily_minutes,"
        "exam_date=excluded.exam_date,priority=excluded.priority,goal=excluded.goal,"
        "major=excluded.major,subjects=excluded.subjects,updated_at=excluded.updated_at",
        (user_id, constraints.get("plan_mode"), constraints.get("daily_minutes"),
         constraints.get("exam_date"), constraints.get("priority"),
         constraints.get("goal"), constraints.get("major"), subjects, store.now()))
    stats = build_stats(store, user_id, "week")
    ctx = build_context(store, user_id, stats, course_id)
    p = build_plan_prompt(ctx, constraints)
    data = generate_json(store, user_id, "plan", p,
                         lambda: _fallback_plan(ctx, constraints), model=model)
    data = normalize_plan(data, ctx, constraints)
    # 按考试日期铺满的计划可能是几十到几百条，不能再截断成 12 条。
    tasks = [t for t in (data.get("tasks") or []) if isinstance(t, dict)][:MAX_PLAN_DAYS * 3]
    plan_id, created = None, []
    exam_iso = _exam_date_from(constraints).isoformat()
    if persist:
        plan_id = store.execute(
            "INSERT INTO study_plans (user_id,title,source,start_date,end_date,status,created_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (user_id, data.get("title") or "AI 生成学习计划", "ai",
             f"{date.today().isoformat()} 00:00:00", exam_iso,
             "active", store.now()))
        for t in tasks:  # 硬上限：即便模型不守输出限制，也不撑爆演示库
            title = str(t.get("title") or "学习任务")
            amount = str(t.get("amount") or "").strip()
            if amount and amount not in title:
                title = f"{title}（{amount[:20]}）"[:120]
            tid = store.execute(
                "INSERT INTO plan_tasks (plan_id,title,description,resource_url,course_id,due_date,status,created_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (plan_id, title[:120], t.get("description", ""),
                 t.get("resource_url"), t.get("course_id") or ctx["course_context"]["course_id"],
                 f"{t.get('date', date.today().isoformat())} 00:00:00", "pending", store.now()))
            created.append({"id": tid, **t})
    else:
        created = [{"index": i, **t} for i, t in enumerate(tasks)]
    return {"plan_id": plan_id, "title": data.get("title"),
            "diagnosis": data.get("diagnosis"), "tasks": created,
            "daily": data.get("daily") or [],
            "phases": data.get("phases") or [],
            "stages": data.get("stages") or [],
            "schedule": data.get("schedule") or {},
            "syllabus_subject": data.get("syllabus_subject"),
            "source": "ai", "persisted": bool(persist),
            "constraints": constraints,
            "stats_range": stats["start"] + "~" + stats["end"],
            "stats": stats,
            "model_used": "offline" if data.get("offline") else (model or AI_LLM_MODEL)}


def run_diagnose(store: Store, user_id: int, plan_id: int,
                 model: str | None = None) -> dict:
    """规则触发 + 自动诊断；建议以 pending 版本留存，绝不自动生效。"""
    stats = build_stats(store, user_id, "week", plan_id)
    hits = should_diagnose(stats)
    ctx = build_context(store, user_id, stats)
    tasks = store.query(
        "SELECT t.id,t.title,t.description,t.due_date,t.status,t.course_id "
        "FROM plan_tasks t JOIN study_plans sp ON sp.id=t.plan_id "
        "WHERE sp.user_id=? AND t.plan_id=?", (user_id, plan_id))
    p = build_adjustment_prompt(stats, tasks, ctx["prefs"])
    data = generate_json(store, user_id, "adjustment", p,
                         lambda: _fallback_adjustments(stats, tasks, ctx),
                         validator=lambda d: validate_adjustments(stats, d),
                         model=model)
    # 保险：模型输出被 evidence 校验全部拦掉时（命名不符 / 数值编造 / 返回空），
    # 用同一份 SQL 统计重新生成规则建议，保证诊断与裁决闭环始终可演示。
    if not data.get("items"):
        fb = validate_adjustments(stats, _fallback_adjustments(stats, tasks, ctx))
        if fb.get("items"):
            data = fb
            data["source_note"] = ("模型建议未通过 evidence 校验，已用基于同一份 SQL 统计的"
                                   "规则建议兜底；每条数值仍可在数据库复算")
    expires = (date.today() + timedelta(days=3)).isoformat()
    version_no = store.one(
        "SELECT COUNT(*) AS n FROM ai_plan_revision WHERE user_id=? AND plan_id=?",
        (user_id, plan_id))["n"] + 1
    rid = store.execute(
        "INSERT INTO ai_plan_revision (user_id,plan_id,trigger_type,stats_json,"
        "adjustments_json,decision,version_no,expires_at,created_at) "
        "VALUES (?,?,?,?,?,'pending',?,?,?)",
        (user_id, plan_id, ";".join(hits) or "weekly", json.dumps(stats, ensure_ascii=False),
         json.dumps(data, ensure_ascii=False), version_no, expires, store.now()))
    return {"revision_id": rid, "version_no": version_no,
            "trigger_hits": hits, "stats": stats,
            "adjustments": data, "expires_at": expires,
            "decision": "pending", "note": "建议不改动原计划；3 天后自动过期，绝不自动生效"}


def run_decide(store: Store, user_id: int, revision_id: int, decision: str,
               accepted_indexes: list[int] | None = None,
               reject_reason: str = "") -> dict:
    """三选一裁决：采纳 / 保留原计划 / 部分采纳；采纳后版本化，旧版归档。"""
    row = store.one("SELECT * FROM ai_plan_revision WHERE id=? AND user_id=?",
                    (revision_id, user_id))
    if not row:
        return {"error": "建议不存在或不属于当前用户"}
    if row["decision"] != "pending":
        return {"error": "该建议已裁决", "decision": row["decision"]}
    if row["expires_at"] and row["expires_at"] < date.today().isoformat():
        store.execute("UPDATE ai_plan_revision SET decision='expired', decided_at=? WHERE id=?",
                      (store.now(), revision_id))
        return {"error": "建议已过期（3 天未处理），未生效"}

    data = json.loads(row["adjustments_json"])
    items = data.get("items", [])
    if decision == "partial":
        items = [items[i] for i in (accepted_indexes or []) if 0 <= i < len(items)]
    elif decision == "rejected":
        items = []

    # 拒绝原因回写偏好：连续因「时间不够」拒绝 → 每日上限变硬约束
    _record_reject_reason(store, user_id, decision, reject_reason)

    new_plan_id = None
    if items:
        new_plan_id = _apply_revision(store, user_id, row["plan_id"], items,
                                      row["version_no"])
    store.execute(
        "UPDATE ai_plan_revision SET decision=?, accepted_indexes=?, reject_reason=?, "
        "new_plan_id=?, decided_at=? WHERE id=?",
        (decision, json.dumps(accepted_indexes or []), reject_reason,
         new_plan_id, store.now(), revision_id))
    return {"decision": decision, "applied": len(items),
            "new_plan_id": new_plan_id, "archived_plan_id": row["plan_id"] if items else None,
            "prefs": get_prefs(store, user_id)}


def _record_reject_reason(store: Store, user_id: int, decision: str,
                          reject_reason: str) -> None:
    """拒绝原因回写偏好（诊断裁决与首次弹窗裁决共用）。"""
    if not reject_reason:
        return
    prefs = get_prefs(store, user_id)
    reasons = json.loads(prefs.get("reject_reasons") or "[]")
    reasons.append({"decision": decision, "reason": reject_reason, "at": store.now()})
    cap = 30 if ("时间不够" in reject_reason or "太满" in reject_reason) else None
    store.execute(
        "UPDATE ai_preference SET reject_reasons=?, daily_minutes_cap=COALESCE(?,daily_minutes_cap), "
        "avoid_new_tasks=COALESCE(?,avoid_new_tasks), updated_at=? WHERE user_id=?",
        (json.dumps(reasons, ensure_ascii=False), cap, 1 if cap else None,
         store.now(), user_id))


def run_onboard_decide(store: Store, user_id: int, plan: dict, decision: str,
                       accepted_indexes: list[int] | None = None,
                       reject_reason: str = "") -> dict:
    """首次进入学习计划弹窗的裁决：这一步才把 AI 计划写进数据库。

    /ai/plan/generate?preview=1 只返回预览、不写 study_plans / plan_tasks，
    所以「否 / 保留原计划」时学习计划表零改动；「部分采纳」只落被勾选的任务。
    采纳后旧 active 计划归档，便于回滚，与 11.2 的版本化流程一致。
    """
    plan = plan if isinstance(plan, dict) else {}
    # 铺满考试周期的计划可能有几百条，不能截断；同时兜底过滤未选板块。
    raw_tasks = [t for t in (plan.get("tasks") or []) if isinstance(t, dict)][:MAX_PLAN_DAYS * 3]
    raw_constraints = plan.get("constraints") if isinstance(plan.get("constraints"), dict) else {}
    allowed = None
    if raw_constraints.get("goal") or raw_constraints.get("subjects"):
        allowed = {p["name"] for p in
                   (syllabus_for({}, raw_constraints).get("phases") or [])}
        allowed |= {"阶段复盘", "考前冲刺"}

    def allowed_task(t: dict) -> bool:
        if allowed is None:
            return True
        return str(t.get("phase") or "").strip() in allowed or not t.get("phase")

    # 先按原始下标过滤，再按勾选下标取任务：避免「过滤掉几条后下标错位」。
    if decision == "partial":
        keep = {int(i) for i in (accepted_indexes or [])
                if isinstance(i, int) and 0 <= i < len(raw_tasks)}
        tasks = [t for i, t in enumerate(raw_tasks) if i in keep and allowed_task(t)]
    elif decision == "accepted":
        tasks = [t for t in raw_tasks if allowed_task(t)]
    else:
        tasks = []
    # 兜底：前端回传的预览可能来自旧版本或模型吐了重复项，落库前先去重
    tasks = _dedupe_task_dicts(tasks)
    _record_reject_reason(store, user_id, decision, reject_reason)

    if not tasks:
        return {"decision": decision, "applied": 0, "active_plan_id": None,
                "prefs": get_prefs(store, user_id),
                "note": "未采纳：学习计划表没有任何改动，你可继续自己新建计划"}

    constraints = plan.get("constraints") if isinstance(plan.get("constraints"), dict) else {}
    exam = _exam_date_from(constraints).isoformat()
    store.execute("UPDATE study_plans SET status='archived' "
                  "WHERE user_id=? AND status='active'", (user_id,))
    plan_id = store.execute(
        "INSERT INTO study_plans (user_id,title,source,start_date,end_date,status,created_at) "
        "VALUES (?,?,?,?,?,?,?)",
        (user_id, str(plan.get("title") or "AI 定制学习计划")[:120], "ai",
         f"{date.today().isoformat()} 00:00:00", exam, "active", store.now()))
    course_id = None
    try:
        row = store.one("SELECT id FROM courses ORDER BY id LIMIT 1")
        course_id = row["id"] if row else None
    except Exception:
        course_id = None
    created_task_ids: list[int] = []
    for t in tasks:
        d = str(t.get("date") or date.today().isoformat())[:10]
        title = str(t.get("title") or "学习任务")[:120]
        amount = str(t.get("amount") or "").strip()
        if amount and amount not in title:
            title = f"{title}（{amount[:20]}）"[:120]
        tid = store.execute(
            "INSERT INTO plan_tasks (plan_id,title,description,resource_url,course_id,due_date,status,created_at) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (plan_id, title,
             str(t.get("description") or "")[:200],
             str(t.get("resource_url") or "")[:300] or None,
             t.get("course_id") or course_id, f"{d} 00:00:00", "pending", store.now()))
        created_task_ids.append(tid)
    return {"decision": decision, "applied": len(tasks), "active_plan_id": plan_id,
            "created_task_ids": created_task_ids,
            "archived_previous": True, "prefs": get_prefs(store, user_id),
            "note": "已采纳：写入 study_plans / plan_tasks，旧计划归档，可回滚"}


def _task_date(value: Any, fallback: date | None = None) -> str:
    """把 SQLite / 前端传来的日期统一成 YYYY-MM-DD，避免时间串比较出错。"""
    text = str(value or "").strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return (fallback or date.today()).isoformat()


# ---------------------------------------------------------------------------
# 可选学习项目录：计划表只让用户「选」，不让用户「写」。
# 每个选项的 resource_url 全部由本模块按真实课程 id / 真实页面路由生成，
# 前端传来的标题与地址一律不采信，保证选完就能跳到对应课程。
# ---------------------------------------------------------------------------
PLAN_MODULE_SPECS = [
    ("单词", "高频核心词", "words"),
    ("语法", "长难句拆解", "course"),
    ("听力", "短篇新闻精听", "course"),
    ("阅读", "仔细阅读专项", "practice"),
    ("写作", "三段式结构", "materials"),
    ("翻译", "段落汉译英", "materials"),
    ("真题", "整套限时演练", "practice"),
    ("错题", "错题复盘", "mistakes"),
    ("答疑", "向 AI 追问疑问", "ai"),
    ("报告", "查看学习报告", "report"),
    ("讨论", "参与学习讨论", "community"),
]

# ---------------------------------------------------------------------------
# 计划表选项目录
# 旧版只读 SQLite courses（演示库里恰好只有一门四级课），导致不管用户选考研
# 数据结构还是六级，下拉里全是四级。这里改成以【网页真实课程目录】为准，
# 并按用户当前考试目标 / 专业 / 板块过滤，URL 仍全部由服务端生成。
# ---------------------------------------------------------------------------
CATALOG_PATHS = (
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "course_catalog.json"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "course_catalog.json"),
)
FORM_LABELS = {
    "course": "知识点精讲", "practice": "典型例题", "materials": "资料研读",
    "mistakes": "错题复盘", "ai": "AI 答疑", "report": "学习报告",
    "community": "学习讨论", "words": "词汇专项",
}
KAOYAN_KEYWORDS = (
    "数据结构", "线性表", "顺序表", "单链表", "栈队列", "二叉树", "最短路径",
    "查找与排序", "计算机组成原理", "操作系统", "计算机网络", "408",
)
CET_KEYWORDS = ("四级", "六级", "听力", "翻译", "单词", "长难句")


def _load_catalog_courses() -> list[dict]:
    """读取网页真实课程目录（id 与页面 #/course/:id 一一对应）。"""
    for path in CATALOG_PATHS:
        try:
            if not os.path.exists(path):
                continue
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            rows = data.get("courses") if isinstance(data, dict) else data
            courses = _norm_courses(rows or [], catalog=True)
            if courses:
                return courses
        except Exception:
            continue
    return []


def _norm_courses(rows: list, catalog: bool = True) -> list[dict]:
    out = []
    for c in rows:
        if not isinstance(c, dict):
            continue
        try:
            cid = int(c.get("id"))
        except (TypeError, ValueError):
            continue
        raw_chapters = c.get("chapters") if catalog else []
        if not catalog:
            try:
                raw_chapters = json.loads(c.get("outline") or "[]")
            except Exception:
                raw_chapters = []
        chapters = []
        for ch in raw_chapters if isinstance(raw_chapters, list) else []:
            if isinstance(ch, dict):
                title = str(ch.get("title") or "").strip()
                lessons = [str(x.get("title") if isinstance(x, dict) else x).strip()
                           for x in (ch.get("lessons") or [])]
            else:
                title, lessons = str(ch).strip(), []
            if title:
                chapters.append({"title": title, "lessons": [x for x in lessons if x]})
        out.append({
            "id": cid, "title": str(c.get("title") or "课程").strip(),
            "direction": str(c.get("direction") or "").strip(),
            "category": str(c.get("category") or "").strip(),
            "chapters": chapters,
        })
    return out


def _courses_for_options(store: Store | None = None, db_courses=None) -> list[dict]:
    courses = _load_catalog_courses()
    if courses:
        return courses
    if db_courses is not None:
        return _norm_courses(db_courses, catalog=False)
    if store is not None:
        rows = store.query(
            "SELECT id,title,outline FROM courses "
            "WHERE status='online' OR status IS NULL ORDER BY id")
        return _norm_courses(rows, catalog=False)
    return []


def _course_text(c: dict) -> str:
    return " ".join([c["title"]] + [
        ch["title"] + " " + " ".join(ch["lessons"]) for ch in c["chapters"]])


SUBJECT_SYNONYMS = {
    "单词": ("词汇", "单词", "核心词"),
    "英语": ("英语", "考研英语", "阅读理解", "词汇"),
    "政治": ("政治", "马原", "毛中特", "史纲", "思修"),
    "数学": ("数学", "高等数学", "线性代数", "概率论"),
    "数据结构": ("数据结构", "线性表", "408"),
    "计算机组成原理": ("计算机组成原理", "组成原理", "408"),
    "计算机网络": ("计算机网络", "网络", "408"),
    "操作系统": ("操作系统", "408"),
    "数据库": ("数据库", "SQL"),
    "阅读理解": ("阅读", "阅读理解"),
    "听力": ("听力",),
    "写作": ("写作", "作文"),
    "翻译": ("翻译",),
}


def _match_courses(courses: list[dict], goal: str,
                   major: str, subjects: list[str]) -> list[dict]:
    """按「考试目标 + 专业 + 板块」筛课。

    关键：用户选了板块却没有任何课程命中时，返回空列表，而不是把全部考研课
    （含数学 / 英语 / 408）都倒出来——医学用户不该在目录里看到高数与计算机。
    """
    scored = []
    for c in courses:
        text = _course_text(c)
        direction, category = c["direction"], c["category"]
        if goal == "考研":
            if direction and direction != "考研":
                continue
            if "四级" in text or "六级" in text:
                continue
        elif goal in ("四级", "六级"):
            if direction == "考研" or (category and category != goal):
                continue
            if goal not in text and "四六级" not in direction:
                continue
        score = 0
        for s in subjects:
            terms = SUBJECT_SYNONYMS.get(s, (s,))
            if any(t and t in text for t in terms):
                score += 3
            elif s and len(s) >= 2 and any(
                    tok and len(tok) >= 2 and tok in text
                    for tok in re.split(r"[与和·、/]", s)):
                score += 1
        if major and major in text:
            score += 1
        scored.append((score, c))
    if subjects:
        scored = [x for x in scored if x[0] > 0]
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    return [c for _, c in scored]


def _module_specs(goal: str) -> list[tuple]:
    if goal == "考研":
        return [
            ("真题", "整套限时演练", "practice"), ("错题", "错题复盘", "mistakes"),
            ("答疑", "向 AI 追问疑问", "ai"), ("报告", "查看学习报告", "report"),
            ("讨论", "参与学习讨论", "community"),
        ]
    specs = list(PLAN_MODULE_SPECS)
    if goal in ("四级", "六级"):
        return [x for x in specs if x[2] not in ("words",) or goal == "四级"]
    return specs


def _context_label(ctx: dict) -> str:
    if not ctx.get("goal"):
        return "未识别考试目标 · 显示全部课程目录"
    parts = [ctx["goal"]]
    if ctx.get("major"):
        parts.append(ctx["major"])
    if ctx.get("subjects"):
        parts.append(" / ".join(ctx["subjects"][:3]))
    return " · ".join(parts)


def _parse_subjects(value) -> list[str]:
    """目录接口从 query 拿到的是 JSON 数组字符串；不依赖被覆盖的 _as_list。"""
    if isinstance(value, (list, tuple)):
        return [str(x).strip() for x in value if str(x).strip()]
    text = str(value or "").strip()
    if not text:
        return []
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return [str(x).strip() for x in parsed if str(x).strip()]
    except Exception:
        pass
    return [x.strip() for x in re.split(r"[,，、/|]", text) if x.strip()]


def infer_plan_context(store: Store | None, user_id: int,
                       explicit: dict | None = None) -> dict:
    """目标来源：前端向导选择 > 服务端约束 > 当前计划任务推断。

    特别处理：服务端还留着上次「四级」约束、但当前计划任务已经是数据结构时，
    以计划任务为准，避免目录仍然出四级课。
    """
    raw = dict(explicit or {})
    goal = str(raw.get("goal") or "").strip()
    major = str(raw.get("major") or "").strip()
    subjects = _parse_subjects(raw.get("subjects"))
    source = "本次选择" if goal else ""
    hints = str(raw.get("hints") or "")

    if not goal and store is not None:
        row = store.one(
            "SELECT goal,major,subjects FROM ai_plan_constraint WHERE user_id=?",
            (user_id,)) or {}
        goal = str(row.get("goal") or "").strip()
        major = major or str(row.get("major") or "").strip()
        subjects = subjects or _parse_subjects(row.get("subjects"))
        source = "服务端记录" if goal else ""

    task_text = hints
    if store is not None:
        plan = store.one(
            "SELECT id FROM study_plans WHERE user_id=? AND status='active' "
            "ORDER BY id DESC LIMIT 1", (user_id,))
        if plan:
            rows = store.query(
                "SELECT title,description FROM plan_tasks WHERE plan_id=? "
                "ORDER BY id DESC LIMIT 30", (plan["id"],))
            task_text += " " + " ".join(
                f"{r.get('title') or ''} {r.get('description') or ''}" for r in rows)
    inferred_goal = ""
    inferred_major = ""
    inferred_subjects: list[str] = []
    medical = [k for k in ("基础医学", "临床医学", "医学综合", "人体解剖",
                           "生理学", "病理学", "内科学", "外科学", "诊断学")
               if k in task_text]
    if medical:
        inferred_goal = "考研"
        inferred_major = "医学"
        for name, _ in MAJOR_SYLLABUS.get("医学", []):
            if name in task_text or any(k in task_text for k in
                                        dict(MAJOR_SYLLABUS.get("医学", [])).get(name, [])):
                inferred_subjects.append(name)
        if not inferred_subjects:
            inferred_subjects = ["基础医学", "临床医学"]
    elif any(k in task_text for k in KAOYAN_KEYWORDS):
        inferred_goal = "考研"
        inferred_major = "计算机"
        for name, _ in MAJOR_SYLLABUS.get("计算机", []):
            if any(k in task_text for k in [name] + list(
                    dict(MAJOR_SYLLABUS.get("计算机", [])).get(name, []))):
                inferred_subjects.append(name)
        if not inferred_subjects:
            inferred_subjects = ["数据结构"]
        if not any(k in task_text for k in ("线性表", "顺序表", "单链表", "树", "图", "查找", "排序")):
            inferred_subjects = ["数据结构"]
    elif "六级" in task_text:
        inferred_goal, inferred_subjects = "六级", ["单词", "阅读", "听力"]
    elif any(k in task_text for k in CET_KEYWORDS):
        inferred_goal, inferred_subjects = "四级", ["单词", "语法", "听力"]

    manual = bool(raw.get("manual"))
    conflict = bool(inferred_goal and not manual and (
        not goal or (inferred_goal == "考研" and goal in ("四级", "六级"))))
    if conflict:
        goal, major, subjects = inferred_goal, inferred_major, inferred_subjects
        source = "当前计划任务"
    elif not goal and inferred_goal and not manual:
        goal, major, subjects = inferred_goal, inferred_major, inferred_subjects
        source = "当前计划任务"

    ctx = {"goal": goal, "major": major, "subjects": subjects[:8],
           "source": source or "未指定", "conflict_resolved": bool(conflict)}
    ctx["label"] = _context_label(ctx)
    return ctx


def _knowledge_options(ctx: dict, courses: list[dict] | None = None) -> list[dict]:
    """「当前目标」分组：每个板块单独分组，并跳到该板块自己的匹配课程。

    旧版所有板块共用 default_course_id，医学的「人体解剖」会跳到高数课；
    现在按板块分别找课，找不到就跳到课程列表，绝不跳到无关课程。
    """
    if not ctx.get("goal"):
        return []
    syllabus = syllabus_for({}, {"goal": ctx["goal"], "major": ctx["major"],
                                 "subjects": ctx["subjects"]})
    courses = courses if courses is not None else _courses_for_options(None)
    out = []
    for phase in syllabus.get("phases") or []:
        name = str(phase.get("name") or "板块")
        matched = _match_courses(courses, ctx.get("goal") or "",
                                 ctx.get("major") or "", [name]) if courses else []
        cid = matched[0]["id"] if matched else None
        group = "当前目标 · " + name
        for sub in (phase.get("subtopics") or [])[:4]:
            for rtype in ("course", "practice"):
                form = FORM_LABELS.get(rtype, "去学习")
                out.append(_option(
                    f"kb:{rtype}:{cid or 0}:{name}:{sub}", group,
                    f"{name} · {sub} · {form}",
                    f"按「{name} › {sub}」学习，系统自动跳到对应课程",
                    name, sub, rtype, cid,
                    resource_url_for(rtype, cid)))
    return out


def build_catalog_options(ctx: dict, courses: list[dict] | None = None,
                          db_courses=None) -> dict:
    """按考试目标生成课程 / 章节 / 课时 / 学习模块选项（纯函数，供两条后端复用）。"""
    courses = courses if courses is not None else _courses_for_options(None, db_courses)
    goal, major = ctx.get("goal") or "", ctx.get("major") or ""
    subjects = ctx.get("subjects") or []
    matched = _match_courses(courses, goal, major, subjects)
    default_cid = matched[0]["id"] if matched else None
    options: list[dict] = []
    include_lessons = bool(goal)

    for c in matched:
        cid, ctitle = c["id"], c["title"]
        url = f"#/course/{cid}"
        if goal:
            course_group = "匹配课程 · " + ctitle[:20]
        else:
            course_group = ("考研课程" if c["direction"] == "考研"
                            else f"{c['category'] or c['direction'] or '站内'}课程")
        chapter_group = "课程章节 · " + ctitle[:16]
        lesson_group = "课程课时 · " + ctitle[:16]
        options.append(_option(
            f"course:{cid}", course_group, ctitle, "进入课程详情，按章节学习",
            "课程", "课程主页", "course", cid, url))
        for ci, ch in enumerate(c["chapters"][:8]):
            ch_title = ch["title"]
            phase = re.sub(r"^第[一二三四五六七八九十\d]+章\s*", "", ch_title).strip() or "课程章节"
            options.append(_option(
                f"chapter:{cid}:{ci}", chapter_group, ch_title,
                f"{ctitle} · {len(ch['lessons'])} 个课时", phase, "章节精讲",
                "course", cid, url))
            if not include_lessons:
                continue
            for li, ltitle in enumerate(ch["lessons"][:6]):
                rtype = "practice" if any(
                    k in ltitle for k in ("练习", "作业", "习题", "题")) else "course"
                options.append(_option(
                    f"lesson:{cid}:{ci}:{li}", lesson_group, ltitle,
                    f"{ctitle} › {ch_title}", phase, ltitle, rtype, cid, url))

    for phase, subtopic, rtype in _module_specs(goal):
        options.append(_option(
            f"module:{rtype}:{phase}", "通用学习模块", f"{phase} · {subtopic}",
            "按板块进入对应资料 / 练习 / 错题 / 答疑模块", phase, subtopic,
            rtype, None, resource_url_for(rtype, default_cid)))

    return {"options": options,
            "groups": list(dict.fromkeys(o["group"] for o in options)),
            "default_course_id": default_cid, "context": ctx,
            "note": "选项来自网页真实课程目录 + 用户当前目标；跳转地址由服务端生成，用户不能手写"}


def resolve_catalog_key(key: str, courses: list[dict] | None = None,
                        db_courses=None) -> dict | None:
    """把自描述的 option_key 还原成选项（URL 始终由服务端重算）。"""
    key = str(key or "").strip()
    if not key or key.startswith("keep:"):
        return None
    courses = courses if courses is not None else _courses_for_options(None, db_courses)
    by_id = {c["id"]: c for c in courses}

    if key.startswith("course:"):
        try:
            c = by_id[int(key.split(":", 1)[1])]
        except (ValueError, IndexError, KeyError):
            return None
        return _option(key, "匹配课程 · " + c["title"][:20], c["title"],
                       "进入课程详情，按章节学习", "课程", "课程主页",
                       "course", c["id"], f"#/course/{c['id']}")
    if key.startswith("chapter:") or key.startswith("lesson:"):
        parts = key.split(":")
        try:
            c = by_id[int(parts[1])]
            ci = int(parts[2])
            ch = c["chapters"][ci]
        except (ValueError, IndexError, KeyError):
            return None
        phase = re.sub(r"^第[一二三四五六七八九十\d]+章\s*", "", ch["title"]).strip() or "课程章节"
        url = f"#/course/{c['id']}"
        if parts[0] == "chapter":
            return _option(key, "课程章节 · " + c["title"][:16], ch["title"],
                           f"{c['title']} · {len(ch['lessons'])} 个课时", phase,
                           "章节精讲", "course", c["id"], url)
        try:
            ltitle = ch["lessons"][int(parts[3])]
        except (ValueError, IndexError):
            return None
        rtype = "practice" if any(
            k in ltitle for k in ("练习", "作业", "习题", "题")) else "course"
        return _option(key, "课程课时 · " + c["title"][:16], ltitle,
                       f"{c['title']} › {ch['title']}", phase, ltitle,
                       rtype, c["id"], url)
    if key.startswith("kb:"):
        parts = key.split(":", 4)
        if len(parts) < 5:
            return None
        rtype = parts[1]
        try:
            cid = int(parts[2]) or None
        except ValueError:
            cid = None
        phase, subtopic = parts[3], parts[4]
        form = FORM_LABELS.get(rtype, "去学习")
        return _option(key, "当前目标 · " + phase,
                       f"{phase} · {subtopic} · {form}",
                       f"按「{phase} › {subtopic}」学习，系统自动跳到对应课程",
                       phase, subtopic, rtype, cid, resource_url_for(rtype, cid))
    if key.startswith("module:"):
        parts = key.split(":", 2)
        if len(parts) < 3:
            return None
        rtype, phase = parts[1], parts[2]
        subtopic = dict((p, s) for p, s, _ in PLAN_MODULE_SPECS).get(phase, phase)
        specs = _module_specs("")
        for p, s, r in specs:
            if p == phase and r == rtype:
                subtopic = s
                break
        return _option(key, "通用学习模块", f"{phase} · {subtopic}",
                       "按板块进入对应资料 / 练习 / 错题 / 答疑模块", phase,
                       subtopic, rtype, None, resource_url_for(rtype, None))
    return None


VALID_ROUTES = {"#/", "#/dashboard", "#/courses", "#/plan",
                "#/resources", "#/report", "#/ai", "#/community"}


def safe_resource_url(url: Any) -> str | None:
    """只放行系统已知的站内路由；模型或前端手写的外链一律丢弃。"""
    text = str(url or "").strip()
    if text in VALID_ROUTES:
        return text
    if re.fullmatch(r"#/course/\d+", text):
        return text
    return None


def _option(key: str, group: str, title: str, subtitle: str, phase: str,
            subtopic: str, rtype: str, course_id: int | None, url: str) -> dict:
    amount = _suggest_amount(rtype, phase, subtopic)
    return {
        "key": key, "group": group, "title": title, "subtitle": subtitle,
        "phase": phase, "subtopic": subtopic,
        "resource_type": rtype, "resource_label": RESOURCE_LABELS.get(rtype, "去学习"),
        "resource_url": safe_resource_url(url) or "#/courses",
        "course_id": course_id,
        "amount": amount, "minutes": _task_minutes(rtype),
    }


def plan_options(store: Store, user_id: int | None = None,
                 constraints: dict | None = None) -> dict:
    """计划表可选项：按用户当前目标，从网页真实课程目录里挑，不再默认四级。"""
    ctx = infer_plan_context(store, int(user_id or 3), constraints)
    courses = _courses_for_options(store)
    base = build_catalog_options(ctx, courses=courses)
    options = _knowledge_options(ctx, courses) + base["options"]
    base.update({
        "options": options,
        "groups": list(dict.fromkeys(o["group"] for o in options)),
        "context": ctx,
        "note": "选项来自网页真实课程目录 + 当前考试目标；跳转地址由服务端按课程 id 生成",
    })
    return base


def resolve_plan_option(store: Store, key: str) -> dict | None:
    """把前端选中的 key 翻译成落库字段（含服务端生成的 URL）。"""
    key = str(key or "").strip()
    if key.startswith("keep:"):
        try:
            tid = int(key.split(":", 1)[1])
        except (ValueError, IndexError):
            return None
        row = store.one(
            "SELECT id,title,description,resource_url,course_id FROM plan_tasks WHERE id=?",
            (tid,))
        if not row:
            return None
        return {"title": row["title"], "description": row["description"],
                "resource_url": safe_resource_url(row["resource_url"]),
                "course_id": row["course_id"]}
    opt = resolve_catalog_key(key, courses=_courses_for_options(store))
    if not opt:
        return None
    return {
        "title": f"{opt['title']}（{opt['amount']}）"[:120],
        "description": f"板块：{opt['phase']} › {opt['subtopic']}"[:200],
        "resource_url": opt["resource_url"],
        "course_id": opt["course_id"],
    }


def dedupe_plan_tasks(store: Store, user_id: int,
                      plan_id: int | None = None) -> dict:
    """合并 plan_tasks 里「同一天 + 同一标题」的重复行（旧版保存 bug 的残留）。

    保留信息更完整的一条（已完成 > 有跳转地址 > 较早创建），删除其余重复行；
    不同日期的同名任务属于正常的多天安排，不会合并。客观数值仍由剩余真实行
    重新 SQL 聚合，不做任何人工填数。
    """
    if plan_id:
        plan = store.one("SELECT id FROM study_plans WHERE id=? AND user_id=?",
                         (plan_id, user_id))
    else:
        plan = store.one(
            "SELECT id FROM study_plans WHERE user_id=? AND status='active' "
            "ORDER BY id DESC LIMIT 1", (user_id,))
    if not plan:
        return {"plan_id": None, "removed": 0, "removed_ids": []}
    pid = plan["id"]
    rows = store.query(
        "SELECT id,title,due_date,status,resource_url FROM plan_tasks "
        "WHERE plan_id=? ORDER BY id", (pid,))

    def score(r: dict) -> int:
        done = 2 if str(r["status"] or "") in ("completed", "done", "1") else 0
        return done + (1 if r["resource_url"] else 0)

    best: dict[tuple, dict] = {}
    removed: list[int] = []
    for r in rows:
        key = (re.sub(r"[（(][^）)]*[）)]|\s+", "", str(r["title"] or "")),
               _task_date(r["due_date"])[:10])
        if key not in best:
            best[key] = r
            continue
        cur = best[key]
        if score(r) > score(cur):
            removed.append(cur["id"])
            best[key] = r
        else:
            removed.append(r["id"])
    for tid in removed:
        store.execute("DELETE FROM plan_tasks WHERE id=? AND plan_id=?", (tid, pid))
    return {"plan_id": pid, "removed": len(removed), "removed_ids": removed,
            "note": "只合并同一天完全相同的重复任务；完成状态优先保留，数值仍由真实记录 SQL 复算"}


def get_plan_table(store: Store, user_id: int, plan_id: int | None = None) -> dict:
    """供网页「AI 计划表」读取：按日期返回当前计划的完整任务清单。"""
    if plan_id:
        plan = store.one("SELECT * FROM study_plans WHERE id=? AND user_id=?",
                         (plan_id, user_id))
    else:
        plan = store.one(
            "SELECT * FROM study_plans WHERE user_id=? AND status='active' "
            "ORDER BY id DESC LIMIT 1", (user_id,))
    if not plan:
        return {"plan_id": None, "title": None, "tasks": [],
                "note": "当前用户暂无学习计划"}
    rows = store.query(
        "SELECT id,title,description,resource_url,course_id,due_date,status,created_at "
        "FROM plan_tasks WHERE plan_id=? ORDER BY due_date,id", (plan["id"],))
    tasks = []
    for row in rows:
        t = dict(row)
        t["date"] = _task_date(t.get("due_date"))[:10]
        tasks.append(t)
    return {"plan_id": plan["id"], "title": plan.get("title"),
            "start_date": plan.get("start_date"), "end_date": plan.get("end_date"),
            "tasks": tasks}


def update_plan_table(store: Store, user_id: int, plan_id: int,
                      tasks: list[dict], deleted_ids: list[Any] | None = None) -> dict:
    """用户在计划表里手工调整：只改用户勾选的字段，不重新计算任何客观数值。"""
    plan = store.one("SELECT id FROM study_plans WHERE id=? AND user_id=?",
                     (plan_id, user_id))
    if not plan:
        raise ValueError("计划不存在或不属于当前用户")
    # 先清掉旧版残留的重复行，再按本次提交写入；同一天同一内容只允许一条
    dedupe_plan_tasks(store, user_id, plan_id)
    existing = {r["id"] for r in store.query(
        "SELECT id FROM plan_tasks WHERE plan_id=?", (plan_id,))}

    deleted: list[int] = []
    for raw in deleted_ids or []:
        try:
            tid = int(raw)
        except (TypeError, ValueError):
            continue
        if tid in existing:
            store.execute("DELETE FROM plan_tasks WHERE id=? AND plan_id=?", (tid, plan_id))
            deleted.append(tid)
            existing.discard(tid)

    created: list[int] = []
    updated: list[int] = []
    for item in tasks or []:
        if not isinstance(item, dict):
            continue
        raw_id = item.get("id")
        try:
            tid = int(raw_id)
        except (TypeError, ValueError):
            tid = None
        day = _task_date(item.get("date") or item.get("due_date")) + " 00:00:00"
        status = str(item.get("status") or "pending")
        if status == "done":
            status = "completed"
        if status not in ("pending", "completed"):
            status = "pending"

        # 计划表只传 option_key：标题、建议量、跳转地址全部由服务端按目录生成。
        # keep:<id> 表示「保持原任务」，此时只改日期/完成状态，不动内容与 URL。
        opt_key = str(item.get("option_key") or "").strip()
        if opt_key.startswith("keep:") and tid and tid in existing:
            store.execute(
                "UPDATE plan_tasks SET due_date=?,status=? WHERE id=? AND plan_id=?",
                (day, status, tid, plan_id))
            updated.append(tid)
            continue
        resolved = resolve_plan_option(store, opt_key) if opt_key else None
        if resolved:
            title = str(resolved.get("title") or "学习任务")[:120]
            desc = str(resolved.get("description") or "")[:200]
            resource = safe_resource_url(resolved.get("resource_url"))
            course_id = resolved.get("course_id")
        else:
            # 兼容旧调用：标题可传，但地址必须在系统白名单内，杜绝手写外链。
            title = str(item.get("title") or "学习任务").strip()[:120] or "学习任务"
            desc = str(item.get("description") or "")[:200]
            resource = safe_resource_url(item.get("resource_url"))
            course_id = item.get("course_id")

        if tid and tid in existing:
            store.execute(
                "UPDATE plan_tasks SET title=?,description=?,resource_url=?,due_date=?,"
                "status=?,course_id=? WHERE id=? AND plan_id=?",
                (title, desc, resource, day, status, course_id, tid, plan_id))
            updated.append(tid)
        else:
            new_id = store.execute(
                "INSERT INTO plan_tasks (plan_id,title,description,resource_url,course_id,"
                "due_date,status,created_at) VALUES (?,?,?,?,?,?,?,?)",
                (plan_id, title, desc, resource, course_id, day, status, store.now()))
            created.append(new_id)

    # 提交里若仍有同一天相同内容（旧前端 / 重复点击），再合并一次
    cleaned = dedupe_plan_tasks(store, user_id, plan_id)
    result = get_plan_table(store, user_id, plan_id)
    result.update({"updated": updated, "created": created, "deleted": deleted,
                   "deduplicated": cleaned["removed"],
                   "note": "用户手工调整已写入 plan_tasks，重复任务已合并；"
                           "未改动学习时长、完成率等客观统计的原始数据"})
    return result


def rollover_plan_tasks(store: Store, user_id: int, plan_id: int,
                        task_ids: list[Any], strategy: str) -> dict:
    """跨天维护：按日期自然推进；有未完成任务时由用户选择顺延或重新分配。"""
    table = get_plan_table(store, user_id, plan_id)
    if not table.get("plan_id"):
        raise ValueError("计划不存在或不属于当前用户")
    today = date.today().isoformat()
    wanted = set()
    for raw in task_ids or []:
        try:
            wanted.add(int(raw))
        except (TypeError, ValueError):
            continue
    overdue = [t for t in table["tasks"]
               if t["id"] in wanted and t.get("date", "")[:10] < today
               and t.get("status") == "pending"]
    if strategy == "keep" or not overdue:
        return {"strategy": strategy, "moved": [], "table": table,
                "note": "没有顺延任何任务，原计划保持不变"}

    moved: list[dict] = []
    if strategy == "today":
        for t in overdue:
            store.execute("UPDATE plan_tasks SET due_date=? WHERE id=? AND plan_id=?",
                          (today + " 00:00:00", t["id"], plan_id))
            moved.append({"id": t["id"], "from": t["date"], "to": today})
        note = f"已把 {len(moved)} 条未完成任务顺延到今天"
    elif strategy == "redistribute":
        end = _task_date(table.get("end_date"), date.today() + timedelta(days=7))
        try:
            days_left = max(1, min(14, (date.fromisoformat(end) - date.today()).days + 1))
        except ValueError:
            days_left = 7
        for i, t in enumerate(overdue):
            target = (date.today() + timedelta(days=i % days_left)).isoformat()
            store.execute("UPDATE plan_tasks SET due_date=? WHERE id=? AND plan_id=?",
                          (target + " 00:00:00", t["id"], plan_id))
            moved.append({"id": t["id"], "from": t["date"], "to": target})
        note = (f"已按剩余 {days_left} 天把 {len(moved)} 条未完成任务重新分配；"
                "只改排期，不改动任务内容")
    else:
        raise ValueError("未知的顺延方式：" + str(strategy))
    return {"strategy": strategy, "moved": moved,
            "table": get_plan_table(store, user_id, plan_id), "note": note}


def _apply_revision(store: Store, user_id: int, plan_id: int,
                    items: list[dict], version_no: int) -> int:
    """版本化：复制计划与任务为新计划 → 应用 diff → 旧计划归档，支持回滚。"""
    old = store.one("SELECT * FROM study_plans WHERE id=? AND user_id=?", (plan_id, user_id))
    if not old:
        raise ValueError("原计划不存在")
    new_id = store.execute(
        "INSERT INTO study_plans (user_id,title,source,start_date,end_date,status,created_at) "
        "VALUES (?,?,?,?,?,?,?)",
        (user_id, f"{old['title']} · AI 调整 v{version_no + 1}", "ai",
         old["start_date"], old["end_date"], "active", store.now()))
    id_map = {}
    for t in store.query("SELECT * FROM plan_tasks WHERE plan_id=?", (plan_id,)):
        nid = store.execute(
            "INSERT INTO plan_tasks (plan_id,title,description,resource_url,course_id,due_date,status,created_at) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (new_id, t["title"], t["description"], t["resource_url"], t["course_id"],
             t["due_date"], t["status"], store.now()))
        id_map[t["id"]] = nid
    for it in items:
        action = it.get("action")
        tid = id_map.get(it.get("task_id"))
        if action == "insert":
            t = it.get("task") or {}
            store.execute(
                "INSERT INTO plan_tasks (plan_id,title,description,resource_url,course_id,due_date,status,created_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (new_id, t.get("title", "补充任务"), t.get("description", ""),
                 t.get("resource_url"), t.get("course_id"),
                 f"{str(t.get('due_date') or date.today().isoformat())[:10]} 00:00:00",
                 "pending", store.now()))
        elif action == "delete" and tid:
            store.execute("DELETE FROM plan_tasks WHERE id=?", (tid,))
        elif action in ("modify", "move") and tid:
            field = it.get("field")
            if field not in ("title", "description", "due_date", "status", "course_id"):
                continue
            value = it.get("to")
            if field == "due_date" and value:
                value = f"{str(value)[:10]} 00:00:00"
            store.execute(f"UPDATE plan_tasks SET {field}=? WHERE id=?", (value, tid))
    store.execute("UPDATE study_plans SET status='archived' WHERE id=?", (plan_id,))
    return new_id


def run_grade(store: Store, user_id: int, payload: dict,
              model: str | None = None) -> dict:
    """作业自动批改：评分按 rubric，偏好只影响讲解；结果落库并回写知识点掌握度。"""
    stats = build_stats(store, user_id, "week")
    ctx = build_context(store, user_id, stats)
    p = build_grading_prompt(ctx, payload)
    data = generate_json(store, user_id, "grading", p,
                         lambda: _fallback_grade(payload), model=model)
    grade_id = store.execute(
        "INSERT INTO ai_homework_grade (user_id,problem_id,language,code,score,max_score,"
        "dimensions_json,issues_json,suggestions_json,knowledge_points_json,summary,"
        "prompt_version,model,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (user_id, payload.get("problem_id", ""), payload.get("language", "python"),
         payload.get("code", ""), data.get("score"), data.get("max_score", 100),
         json.dumps(data.get("dimensions", []), ensure_ascii=False),
         json.dumps(data.get("issues", []), ensure_ascii=False),
         json.dumps(data.get("suggestions", []), ensure_ascii=False),
         json.dumps(data.get("knowledge_points", []), ensure_ascii=False),
         data.get("summary", ""), PROMPT_VERSION,
         "offline" if data.get("offline") else AI_LLM_MODEL, store.now()))
    # 知识点掌握度回写：批改结果成为下一轮画像/报告的真实数据源
    for kp in data.get("knowledge_points", []) or []:
        if isinstance(kp, dict) and kp.get("name"):
            store.execute(
                "INSERT INTO ai_quiz_record (user_id,course_id,kp_name,is_correct,answered_at,source) "
                "VALUES (?,?,?,?,?,?)",
                (user_id, payload.get("course_id"), kp["name"],
                 1 if kp.get("correct") else 0, store.now(), "homework_grade"))
    return {"grade_id": grade_id, **data,
            "note": "评分依据 rubric，用户偏好不影响分数；结果已落库 ai_homework_grade"}


def run_report(store: Store, user_id: int, period: str = "week",
               model: str | None = None) -> dict:
    """结构化分析报告：兼容前端现有字段 + 补齐指导书要求的薄弱点与依据。"""
    stats = build_stats(store, user_id, period)
    ctx = build_context(store, user_id, stats)
    p = build_report_prompt(ctx, stats, period)
    data = generate_json(store, user_id, "report", p,
                         lambda: _fallback_report(ctx, stats, period), model=model)
    data.update({
        # 前端 Report.vue 直接读的三个字段，保持零改动可用
        "course_count": stats["course_count"],
        "total_study_minutes": stats["total_study_minutes"],
        "avg_progress": stats["avg_progress"],
        "records": stats["records"],
        "completion_rate": stats["completion_rate"],
        "weak_points_facts": stats["weak_points"],
        "source_tables": stats["source_tables"],
    })
    return data


def run_prefs(store: Store, user_id: int, patch: dict | None = None) -> dict:
    return save_prefs(store, user_id, patch) if patch else get_prefs(store, user_id)


# ---------------------------------------------------------------------------
# 8. 自测：复制真实库 → 造 AI 数据 → 跑六步闭环（不污染原库）
# ---------------------------------------------------------------------------

def self_test() -> None:
    import tempfile
    tmp = os.path.join(tempfile.gettempdir(), "ai_engine_selftest.db")
    shutil.copyfile(AI_DB_PATH, tmp)
    store = Store(tmp)
    uid = 3  # 真实工程里的 student 账号
    # 副本里先清掉演示数据，保证每次自测结果稳定（原库不受影响）
    for t in ("learning_progress", "ai_quiz_record", "ai_homework_grade",
              "ai_plan_revision", "ai_call_log", "ai_preference", "ai_plan_constraint"):
        store.execute(f"DELETE FROM {t} WHERE user_id=?", (uid,))
    for p in store.query("SELECT id FROM study_plans WHERE user_id=?", (uid,)):
        store.execute("DELETE FROM plan_tasks WHERE plan_id=?", (p["id"],))
    store.execute("DELETE FROM study_plans WHERE user_id=?", (uid,))
    print("=" * 68)
    print("AI 内核自测 · 数据源：", tmp)
    print("=" * 68)
    print("\n[0] AI 专用表已就绪：",
          [t for t in store.tables() if t.startswith("ai_") or t == "ai_plan_revision"])

    # 用户先按意愿自建计划（每天能学多久、想先攻哪块，是数据库观测不到的主观真值）
    today = date.today()
    self_plan = store.execute(
        "INSERT INTO study_plans (user_id,title,source,start_date,end_date,status,created_at) "
        "VALUES (?,?,?,?,?,?,?)",
        (uid, "我的自建计划（每日 60 分钟）", "manual",
         f"{today.isoformat()} 00:00:00", "2026-12-20 00:00:00",
         "active", store.now()))
    for title, status in [("听力真题一套", "done"), ("作文模板背诵", "pending"),
                          ("翻译练习", "pending")]:
        store.execute(
            "INSERT INTO plan_tasks (plan_id,title,description,course_id,due_date,status,created_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (self_plan, title, "用户自建", 1, f"{today.isoformat()} 00:00:00",
             status, store.now()))

    # 造真实落库的学习记录（正式使用由 seed_ai_data.py 批量导入）
    for i, (secs, prog) in enumerate([(1800, 30), (1200, 45), (900, 20), (1500, 35)]):
        day = (today - timedelta(days=3 - i)).isoformat()
        store.execute(
            "INSERT INTO learning_progress (user_id,course_id,material_id,progress,last_position,updated_at) "
            "VALUES (?,?,?,?,?,?)", (uid, 1, 1, prog, secs, f"{day} 10:00:00"))
    for kp, marks in [("等价无穷小替换", [1, 0, 0, 1, 0, 0]),
                      ("虚拟语气", [1, 0, 1, 0, 0]),
                      ("听力主旨题", [1, 1, 0, 1])]:
        for m in marks:
            store.execute(
                "INSERT INTO ai_quiz_record (user_id,course_id,kp_name,is_correct,answered_at) "
                "VALUES (?,?,?,?,?)", (uid, 1, kp, m, f"{today.isoformat()} 12:00:00"))

    stats = build_stats(store, uid, "week")
    print("\n[1] 数据库聚合：", json.dumps(
        {k: stats[k] for k in ("total_study_minutes", "avg_progress", "planned_tasks",
                               "done_tasks", "completion_rate", "active_days",
                               "avg_daily_minutes", "weak_points")}, ensure_ascii=False))
    print("[2] 规则触发：", should_diagnose(stats))

    chat = run_chat(store, uid, [{"role": "user", "content": "等价无穷小替换什么时候能用？"}])
    print("[3] 答疑风格：", chat["style"], "（", chat["style_source"], "）")
    print("    ", render_chat_text(chat).splitlines()[0][:90])

    plan = run_plan_generate(store, uid, {"plan_mode": "夯实基础", "daily_minutes": 60,
                                          "exam_date": "2026-12-20", "priority": "听力"})
    print("[4] AI 生成计划：plan_id =", plan["plan_id"], "任务数 =", len(plan["tasks"]))

    diag = run_diagnose(store, uid, plan["plan_id"])
    print("[5] 诊断建议：", len(diag["adjustments"]["items"]), "条，命中规则",
          len(diag["trigger_hits"]), "条")

    dec = run_decide(store, uid, diag["revision_id"], "partial", [0], "时间不够，不想加新任务")
    print("[6] 部分采纳：", dec["decision"], "应用", dec["applied"], "条 → 新计划",
          dec["new_plan_id"], "；偏好回写 daily_minutes_cap =", dec["prefs"]["daily_minutes_cap"])

    grade = run_grade(store, uid, {"problem_id": "P001", "language": "python",
                                   "code": "def f(a):\n    return a[0]\n",
                                   "rubric": {"max_score": 100, "正确性": 60, "边界": 40}})
    print("[7] 作业批改：", grade["score"], "分，落库 grade_id =", grade["grade_id"])

    rep = run_report(store, uid, "week")
    print("[8] 周报：", rep["overview"])
    print("    薄弱点：", [w["name"] for w in rep["weak_points_facts"]])

    print("\n[9] 落库校验：")
    for t in ("ai_quiz_record", "ai_homework_grade", "ai_plan_revision",
              "ai_call_log", "study_plans", "plan_tasks"):
        print(f"    {t}: {store.one('SELECT COUNT(*) AS n FROM ' + t)['n']} 行")
    store.close()
    print("\n完成。未配置 AI_LLM_API_KEY 时以上全部走规则兜底，数值仍来自真实 SQL。")


if __name__ == "__main__":
    self_test()
