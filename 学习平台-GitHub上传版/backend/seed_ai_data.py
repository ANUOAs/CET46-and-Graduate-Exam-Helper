#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AI 模块演示数据：生成 CSV 表格 → 批量导入【真实数据库】。

对应实验要求（基于Python的AI实践问题.txt 第 1、6 条）：
  1、搞清楚数据库在哪里，要求 AI 数据存放在真实数据库 … 查看和验证有什么 table、里面什么内容
  6、数据可以由 AI 模拟生成表格，然后做个批量导入数据库的功能，把表格导入数据库

数据本身是模拟生成的（用于演示/测试），但**一旦导入就是 learning_platform.db 里
的真实记录**；AI 模块只用 SQL 从这些表聚合，不读取内存里的假数据。
生产环境把 CSV 换成真实埋点导出的表即可，导入流程不变。

用法（在 deploy/ 目录下）：
  python seed_ai_data.py                 # 生成 CSV + 导入（默认 user_id=3 student）
  python seed_ai_data.py --export       # 只生成 CSV 表格，不碰数据库
  python seed_ai_data.py --import       # 只把已有 CSV 导入数据库
  python seed_ai_data.py --reset        # 清除本脚本导入的演示数据（需显式指定）
  python seed_ai_data.py --db ../learning_platform.db --user-id 3 --csv-dir ai_seed_csv
  python seed_ai_data.py --verify       # 只验证：打印表、行数与聚合结果
"""
from __future__ import annotations

import argparse
import csv
import os
import sqlite3
import sys
from datetime import date, timedelta

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.path.join(HERE, "learning_platform.db")
DEFAULT_CSV = os.path.join(HERE, "ai_seed_csv")
DEMO_PLAN_TITLE = "【演示】用户自建计划（每日 60 分钟）"

CSV_FILES = ("learning_progress.csv", "ai_quiz_record.csv",
             "ai_homework_grade.csv", "plan_tasks.csv")


# ---------------------------------------------------------------------------
# 1. 生成表格
# ---------------------------------------------------------------------------

def make_rows(user_id: int, course_id: int = 1, material_id: int = 1):
    today = date.today()
    d = lambda i: (today - timedelta(days=i)).isoformat()

    # 学习时长/进度：7 天，日均偏低（约 20 分钟），用于触发「计划过于乐观」诊断
    seconds = [1800, 1500, 900, 1200, 600, 1500, 900]
    progress = [25, 32, 34, 40, 42, 51, 55]
    lp = [{"user_id": user_id, "course_id": course_id, "material_id": material_id,
           "progress": progress[i], "last_position": seconds[i],
           "updated_at": f"{d(6 - i)} 20:30:00"} for i in range(7)]

    # 知识点测验：两个低于 50%（薄弱点），一个高于 50%（不触发）
    quiz_spec = [
        ("等价无穷小替换 / 听力主旨题", [1, 0, 0, 1, 0, 0]),
        ("虚拟语气 / 作文三段式", [1, 0, 1, 0, 0]),
        ("四级高频词汇", [1, 1, 0, 1, 1]),
    ]
    quiz = []
    for kp, marks in quiz_spec:
        for j, m in enumerate(marks):
            quiz.append({"user_id": user_id, "course_id": course_id,
                         "kp_name": kp, "is_correct": m,
                         "answered_at": f"{d(6 - j)} 12:00:00", "source": "seed"})

    # 历史作业批改：平均分低于 60，触发「作业薄弱」规则
    grades = [
        {"user_id": user_id, "problem_id": "SEED-P001", "language": "python",
         "code": "def find_max(a):\n    m = 0\n    for i in range(len(a)-1):\n        if a[i] > m: m = a[i]\n    return m\n",
         "score": 58, "max_score": 100,
         "summary": "循环边界漏掉最后一个元素；未处理空列表",
         "created_at": f"{d(4)} 21:00:00", "prompt_version": "seed", "model": "seed"},
        {"user_id": user_id, "problem_id": "SEED-P002", "language": "python",
         "code": "def avg(xs):\n    return sum(xs)/len(xs)\n",
         "score": 72, "max_score": 100,
         "summary": "逻辑正确，缺少除零与空输入校验",
         "created_at": f"{d(1)} 21:00:00", "prompt_version": "seed", "model": "seed"},
    ]

    # 用户自建计划任务：5 条中 2 条完成 → 完成率 40% < 50%
    tasks = [
        {"title": "听力真题一套（精听）", "description": "用户自建：每天 60 分钟",
         "course_id": course_id, "due_date": d(5), "status": "done"},
        {"title": "背诵四级高频词汇 50 个", "description": "用户自建",
         "course_id": course_id, "due_date": d(4), "status": "done"},
        {"title": "练习四级作文一篇", "description": "用户自建",
         "course_id": course_id, "due_date": d(2), "status": "pending"},
        {"title": "翻译真题两篇", "description": "用户自建",
         "course_id": course_id, "due_date": d(1), "status": "pending"},
        {"title": "章节自测", "description": "用户自建",
         "course_id": course_id, "due_date": d(0), "status": "pending"},
    ]
    return {"learning_progress.csv": lp, "ai_quiz_record.csv": quiz,
            "ai_homework_grade.csv": grades, "plan_tasks.csv": tasks}


def export_csv(csv_dir: str, user_id: int) -> dict:
    os.makedirs(csv_dir, exist_ok=True)
    rows = make_rows(user_id)
    for name, data in rows.items():
        path = os.path.join(csv_dir, name)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
            w.writeheader()
            w.writerows(data)
        print(f"  生成 {name:<28} {len(data):>3} 行 → {path}")
    return rows


def read_csv(csv_dir: str) -> dict:
    out = {}
    for name in CSV_FILES:
        path = os.path.join(csv_dir, name)
        if not os.path.isfile(path):
            raise FileNotFoundError(f"缺少 {path}，请先运行 --export")
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            out[name] = list(csv.DictReader(f))
    return out


# ---------------------------------------------------------------------------
# 2. 批量导入真实数据库
# ---------------------------------------------------------------------------

def connect(db_path: str) -> sqlite3.Connection:
    if not os.path.isfile(db_path):
        raise FileNotFoundError(f"找不到数据库：{db_path}。用 --db 指定 learning_platform.db")
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    schema = os.path.join(HERE, "ai_schema.sql")
    with open(schema, "r", encoding="utf-8") as f:
        # 文件末尾的核对 SQL 全部以 -- 注释，executescript 会自动忽略
        con.executescript(f.read())
    con.commit()
    return con


def reset(con: sqlite3.Connection, user_id: int) -> None:
    """恢复演示初始状态：清掉 seed 数据 + 多轮联调产生的 AI 计划/结论/会话。

    只作用于指定 user_id（默认 3 = student），绝不触碰其他用户与原有业务表结构；
    这样答辩前跑一次「--reset」再跑「--all」，就能拿到干净、可复现的演示数值。
    """
    print("\n[reset] 将清除以下演示与联调数据：")
    checks = [
        ("learning_progress", "SELECT COUNT(*) FROM learning_progress WHERE user_id=?", (user_id,)),
        ("AI 生成/调整的计划", "SELECT COUNT(*) FROM study_plans WHERE user_id=? AND source='ai'", (user_id,)),
        ("ai_plan_revision", "SELECT COUNT(*) FROM ai_plan_revision WHERE user_id=?", (user_id,)),
        ("ai_homework_grade", "SELECT COUNT(*) FROM ai_homework_grade WHERE user_id=?", (user_id,)),
        ("ai_call_log", "SELECT COUNT(*) FROM ai_call_log WHERE user_id=?", (user_id,)),
        ("ai_sessions", "SELECT COUNT(*) FROM ai_sessions WHERE user_id=?", (user_id,)),
    ]
    for name, sql, args in checks:
        print(f"  {name}: {con.execute(sql, args).fetchone()[0]} 行")

    # 1) AI 生成/调整出来的计划（source='ai'）及其任务；原有业务种子计划保留
    ai_plans = con.execute(
        "SELECT id FROM study_plans WHERE user_id=? AND source='ai'", (user_id,)).fetchall()
    for p in ai_plans:
        con.execute("DELETE FROM plan_tasks WHERE plan_id=?", (p["id"],))
    con.execute("DELETE FROM study_plans WHERE user_id=? AND source='ai'", (user_id,))

    # 2) 本脚本导入的自建计划
    plan = con.execute("SELECT id FROM study_plans WHERE user_id=? AND title=?",
                       (user_id, DEMO_PLAN_TITLE)).fetchall()
    for p in plan:
        con.execute("DELETE FROM plan_tasks WHERE plan_id=?", (p["id"],))
        con.execute("DELETE FROM study_plans WHERE id=?", (p["id"],))

    # 3) AI 模块运行产生的结论、日志、会话与偏好（ai_messages 通过 session_id 关联）
    con.execute("DELETE FROM ai_messages WHERE session_id IN "
                "(SELECT id FROM ai_sessions WHERE user_id=?)", (user_id,))
    for table in ("ai_sessions", "ai_plan_revision", "ai_homework_grade", "ai_call_log",
                  "ai_preference", "ai_plan_constraint", "ai_quiz_record"):
        con.execute(f"DELETE FROM {table} WHERE user_id=?", (user_id,))
    con.execute("DELETE FROM learning_progress WHERE user_id=?", (user_id,))
    con.commit()
    print("  已清除。接着执行 python seed_ai_data.py --all 可重新导入干净的演示数据。")


def import_rows(con: sqlite3.Connection, rows: dict, user_id: int) -> None:
    now = date.today().isoformat()

    # 用户先按意愿自建计划（主观真值），后续由 AI 依据真实记录调整
    plan = con.execute("SELECT id FROM study_plans WHERE user_id=? AND title=?",
                       (user_id, DEMO_PLAN_TITLE)).fetchone()
    if plan:
        plan_id = plan["id"]
        con.execute("DELETE FROM plan_tasks WHERE plan_id=?", (plan_id,))
    else:
        cur = con.execute(
            "INSERT INTO study_plans (user_id,title,source,start_date,end_date,status,created_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (user_id, DEMO_PLAN_TITLE, "manual", f"{now} 00:00:00",
             "2026-12-31 00:00:00", "active", f"{now} 09:00:00"))
        plan_id = cur.lastrowid

    con.executemany(
        "INSERT INTO learning_progress (user_id,course_id,material_id,progress,last_position,updated_at) "
        "VALUES (?,?,?,?,?,?)",
        [(int(r["user_id"]), int(r["course_id"]), int(r["material_id"]),
          float(r["progress"]), int(r["last_position"]), r["updated_at"])
         for r in rows["learning_progress.csv"]])

    con.executemany(
        "INSERT INTO ai_quiz_record (user_id,course_id,kp_name,is_correct,answered_at,source) "
        "VALUES (?,?,?,?,?,?)",
        [(int(r["user_id"]), int(r["course_id"]), r["kp_name"],
          int(r["is_correct"]), r["answered_at"], r["source"])
         for r in rows["ai_quiz_record.csv"]])

    con.executemany(
        "INSERT INTO ai_homework_grade (user_id,problem_id,language,code,score,max_score,"
        "summary,prompt_version,model,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
        [(int(r["user_id"]), r["problem_id"], r["language"], r["code"],
          float(r["score"]), float(r["max_score"]), r["summary"],
          r["prompt_version"], r["model"], r["created_at"])
         for r in rows["ai_homework_grade.csv"]])

    con.executemany(
        "INSERT INTO plan_tasks (plan_id,title,description,course_id,due_date,status,created_at) "
        "VALUES (?,?,?,?,?,?,?)",
        [(plan_id, r["title"], r["description"], int(r["course_id"]),
          f"{r['due_date']} 00:00:00", r["status"], f"{now} 09:00:00")
         for r in rows["plan_tasks.csv"]])
    con.commit()
    print(f"  已导入，演示计划 id = {plan_id}")


# ---------------------------------------------------------------------------
# 3. 验证：表、行数、以及 AI 真正会用的聚合结果
# ---------------------------------------------------------------------------

def verify(con: sqlite3.Connection, user_id: int) -> None:
    print("\n[验证] 数据库中的表：")
    tables = [r["name"] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    print("  ", ", ".join(tables))

    print("\n[验证] AI 相关表行数：")
    for t in ("learning_progress", "plan_tasks", "study_plans", "ai_quiz_record",
              "ai_homework_grade", "ai_preference", "ai_plan_revision", "ai_call_log"):
        if t in tables:
            n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            print(f"   {t:<24} {n:>4} 行")

    end = date.today().isoformat()
    start = (date.today() - timedelta(days=6)).isoformat()
    r = con.execute(
        "SELECT ROUND(SUM(last_position)/60.0,1) AS mins, ROUND(AVG(progress),2) AS prog, "
        "COUNT(DISTINCT substr(updated_at,1,10)) AS days FROM learning_progress "
        "WHERE user_id=? AND substr(updated_at,1,10) BETWEEN ? AND ?",
        (user_id, start, end)).fetchone()
    print(f"\n[验证] 真实 SQL 聚合（{start}~{end}）")
    print(f"   学习时长 = {r['mins']} 分钟｜平均进度 = {r['prog']}%｜活跃 {r['days']} 天")

    t = con.execute(
        "SELECT SUM(pt.status='done') AS done, COUNT(*) AS total FROM plan_tasks pt "
        "JOIN study_plans sp ON sp.id=pt.plan_id WHERE sp.user_id=?", (user_id,)).fetchone()
    rate = round(t["done"] / t["total"], 2) if t["total"] else 0
    print(f"   任务完成率 = {rate:.0%}（{t['done']}/{t['total']}）")

    print("\n[验证] 薄弱点（正确率 < 50%，AI 报告与路径推荐的数据源）：")
    for w in con.execute(
        "SELECT kp_name, ROUND(SUM(is_correct)*1.0/COUNT(*),2) AS acc, COUNT(*) AS n "
        "FROM ai_quiz_record WHERE user_id=? GROUP BY kp_name HAVING acc<0.5 ORDER BY acc",
            (user_id,)):
        print(f"   {w['kp_name']}: {w['acc']:.0%}（{w['n']} 题）")


def main() -> None:
    ap = argparse.ArgumentParser(description="AI 演示数据：CSV 生成 + 批量导入真实数据库")
    ap.add_argument("--db", default=DEFAULT_DB, help="learning_platform.db 路径")
    ap.add_argument("--user-id", type=int, default=3, help="目标用户 id（默认 3 = student）")
    ap.add_argument("--csv-dir", default=DEFAULT_CSV, help="CSV 输出/读取目录")
    ap.add_argument("--all", dest="do_all", action="store_true",
                    help="完整流程：生成 CSV → 导入 → 验证（不带参数时默认执行）")
    ap.add_argument("--export", action="store_true", help="只生成 CSV")
    ap.add_argument("--import", dest="do_import", action="store_true", help="只导入 CSV")
    ap.add_argument("--verify", action="store_true", help="只验证数据库")
    ap.add_argument("--reset", action="store_true", help="清除本脚本导入的演示数据")
    args = ap.parse_args()
    all_steps = args.do_all or not (args.export or args.do_import or args.verify or args.reset)

    print("=" * 68)
    print("AI 演示数据：CSV 表格 ⇄ 真实数据库")
    print(f"  数据库  {args.db}")
    print(f"  用户    user_id = {args.user_id}")
    print("=" * 68)

    if args.export or all_steps:
        print("\n[1] 生成 CSV 表格")
        export_csv(args.csv_dir, args.user_id)

    if args.do_import or args.reset or args.verify or all_steps:
        con = connect(args.db)
        if args.reset:
            reset(con, args.user_id)
        if args.do_import or all_steps:
            print("\n[2] 批量导入数据库")
            import_rows(con, read_csv(args.csv_dir), args.user_id)
        if args.verify or all_steps:
            verify(con, args.user_id)
        con.close()

    print("\n完成。提示：演示数据是模拟生成的，但已真实落库；AI 报告/计划/答疑的"
          "每个数值都可用 ai_schema.sql 末尾的核对 SQL 复算。")


if __name__ == "__main__":
    main()
