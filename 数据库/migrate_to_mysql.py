# -*- coding: utf-8 -*-
"""把统一 SQLite 库完整迁移到 MySQL（结构 + 数据）。

用法（MySQL 装好后）：
  python migrate_to_mysql.py

连接参数（可用环境变量覆盖）：
  MYSQL_HOST=127.0.0.1  MYSQL_PORT=3306  MYSQL_ROOT=root  MYSQL_ROOT_PWD=123456
  MYSQL_DB=learning_platform  MYSQL_USER=lpuser  MYSQL_USER_PWD=123456
"""
import os
import re
import sqlite3
import sys

import pymysql

# ---- 连接参数 ----
HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
PORT = int(os.getenv("MYSQL_PORT", "3306"))
ROOT = os.getenv("MYSQL_ROOT", "root")
ROOT_PWD = os.getenv("MYSQL_ROOT_PWD", "123456")
DB = os.getenv("MYSQL_DB", "learning_platform")
USER = os.getenv("MYSQL_USER", "lpuser")
USER_PWD = os.getenv("MYSQL_USER_PWD", "123456")

HERE = os.path.dirname(os.path.abspath(__file__))
SQLITE = os.path.join(HERE, "learning_platform.db")


def log(*a):
    print(*a, flush=True)


def root_conn(db=None):
    return pymysql.connect(host=HOST, port=PORT, user=ROOT, password=ROOT_PWD,
                           database=db, charset="utf8mb4", autocommit=True)


# ---- SQLite 类型 -> MySQL 类型 ----
def map_type(t: str) -> str:
    t = t.upper().strip()
    if "INT" in t:
        return "BIGINT" if t.startswith("BIG") else "INT"
    if "REAL" in t or "FLOAT" in t or "DOUBLE" in t or "NUMERIC" in t or "DECIMAL" in t:
        return "DOUBLE"
    if "BLOB" in t:
        return "LONGBLOB"
    if "TEXT" in t or "CLOB" in t:
        return "TEXT"
    if "VARCHAR" in t:
        m = re.search(r"VARCHAR\((\d+)\)", t)
        n = int(m.group(1)) if m else 255
        # utf8mb4 下索引列不宜过长，统一限到 512
        return "VARCHAR(%d)" % min(n, 512)
    if "BOOL" in t:
        return "TINYINT(1)"
    if "DATE" in t:
        return "DATETIME"
    return "TEXT"


def build_mysql_ddl(sqlite_sql: str) -> str:
    """把 SQLite CREATE TABLE 语句转成 MySQL 兼容 DDL。"""
    name = re.search(r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`"]?(\w+)[`"]?',
                     sqlite_sql, re.I)
    if not name:
        return ""
    table = name.group(1)
    body_start = sqlite_sql.find("(")
    body_end = sqlite_sql.rfind(")")
    body = sqlite_sql[body_start + 1:body_end]

    # 按顶层逗号切分（括号内的逗号不切）
    parts, depth, cur, in_str, quote = [], 0, "", False, ""
    for ch in body:
        if in_str:
            cur += ch
            if ch == quote:
                in_str = False
            continue
        if ch in "'\"":
            in_str = True
            quote = ch
            cur += ch
        elif ch == "(":
            depth += 1
            cur += ch
        elif ch == ")":
            depth -= 1
            cur += ch
        elif ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())

    cols_def = []
    pk_cols = []
    for p in parts:
        # 跳过 sqlite 的 UNIQUE(...) / CHECK(...) 等表级约束（保留主键另处理）
        up = p.upper()
        if up.startswith("PRIMARY KEY"):
            m = re.search(r'PRIMARY\s+KEY\s*\(([^)]+)\)', p, re.I)
            if m:
                pk_cols = [x.strip().strip('`"') for x in m.group(1).split(",")]
            continue
        if up.startswith(("UNIQUE", "CHECK", "CONSTRAINT", "FOREIGN")):
            continue
        # 列定义：`col TYPE [constraints]`
        m = re.match(r'[`"]?(\w+)[`"]?\s+([A-Za-z]+(?:\([^)]*\))?)', p)
        if not m:
            continue
        col, typ = m.group(1), m.group(2)
        rest = p[m.end():].strip()
        # 内联 PRIMARY KEY / AUTOINCREMENT
        inline_pk = bool(re.search(r'\bPRIMARY\s+KEY\b', rest, re.I))
        if inline_pk:
            pk_cols = [col]
        autoincr = bool(re.search(r'\bAUTOINCREMENT\b', rest, re.I)) or (inline_pk and "INT" in typ.upper() and col == "id")
        notnull = bool(re.search(r'\bNOT\s+NULL\b', rest, re.I))
        # 默认值：取 DEFAULT 后的字面量
        dm = re.search(r'\bDEFAULT\s+(\'[^\']*\'|"[^"]*"|\(?[^\s,()]+\)?|-?\d+\.?\d*)', rest, re.I)
        default = ""
        if dm:
            dv = dm.group(1).strip()
            if dv.startswith("(") and dv.endswith(")"):
                dv = dv[1:-1]
            default = " DEFAULT " + dv
        mysql_t = map_type(typ)
        # MySQL 不允许 TEXT/BLOB 列带默认值：有默认值时改用 VARCHAR(512)
        if default and mysql_t in ("TEXT", "LONGBLOB"):
            mysql_t = "VARCHAR(512)"
        col_sql = "`%s` %s" % (col, mysql_t)
        if autoincr:
            col_sql += " AUTO_INCREMENT"
        if notnull:
            col_sql += " NOT NULL"
        if default:
            col_sql += default
        cols_def.append(col_sql)

    if pk_cols:
        cols_def.append("PRIMARY KEY (%s)" % ", ".join("`%s`" % c for c in pk_cols))

    ddl = "CREATE TABLE IF NOT EXISTS `%s` (\n  %s\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci" % (
        table, ",\n  ".join(cols_def))
    return table, ddl, cols_def


def main():
    if not os.path.isfile(SQLITE):
        raise SystemExit("SQLite 源库不存在: " + SQLITE)

    log("=== 步骤1/4: 建库与账号 ===")
    con = root_conn()
    with con.cursor() as cur:
        cur.execute("CREATE DATABASE IF NOT EXISTS `%s` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci" % DB)
        cur.execute("CREATE USER IF NOT EXISTS '{u}'@'%' IDENTIFIED BY '{p}'".format(u=USER, p=USER_PWD))
        cur.execute("GRANT ALL PRIVILEGES ON `{db}`.* TO '{u}'@'%'".format(db=DB, u=USER))
        cur.execute("FLUSH PRIVILEGES")
    con.close()
    log("  数据库 %s / 账号 %s 就绪" % (DB, USER))

    log("=== 步骤2/4: 读取 SQLite 结构 ===")
    s = sqlite3.connect("file:" + SQLITE.replace("\\", "/") + "?mode=ro", uri=True)
    s.row_factory = sqlite3.Row
    tables = [r[0] for r in s.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    log("  共 %d 张表" % len(tables))

    log("=== 步骤3/4: 在 MySQL 建表 ===")
    mc = root_conn(DB)
    ddl_map, cols_map = {}, {}
    with mc.cursor() as cur:
        cur.execute("SET FOREIGN_KEY_CHECKS=0")
        for t in tables:
            sql = s.execute("SELECT sql FROM sqlite_master WHERE name=?", (t,)).fetchone()[0]
            res = build_mysql_ddl(sql)
            if not res:
                log("  跳过(无法解析):", t)
                continue
            table, ddl, cols_def = res
            ddl_map[t] = ddl
            cols_map[t] = [re.match(r'[`"]?(\w+)[`"]?\s+', c).group(1) for c in cols_def
                           if c.upper().startswith("`")]
            try:
                cur.execute("DROP TABLE IF EXISTS `%s`" % table)
                cur.execute(ddl)
            except Exception as e:
                log("  建表失败", t, e)
        cur.execute("SET FOREIGN_KEY_CHECKS=1")
    log("  建表完成")

    log("=== 步骤4/4: 复制数据 ===")
    total = 0
    with mc.cursor() as cur:
        for t in tables:
            src_cols = [r[1] for r in s.execute('PRAGMA table_info("%s")' % t)]
            rows = s.execute('SELECT * FROM "%s"' % t).fetchall()
            if not rows:
                log("  %-26s 0 行" % t)
                continue
            # 只插入目标表实际存在的列
            dst_cols = cols_map.get(t, src_cols)
            use = [c for c in src_cols if c in dst_cols]
            ph = ",".join(["%s"] * len(use))
            col_sql = ",".join("`%s`" % c for c in use)
            sql = "INSERT INTO `%s` (%s) VALUES (%s)" % (t, col_sql, ph)
            data = [tuple(r[c] for c in use) for r in rows]
            try:
                cur.executemany(sql, data)
                total += len(data)
                log("  %-26s %d 行" % (t, len(data)))
            except Exception as e:
                log("  写入失败", t, str(e)[:120])
    mc.close()
    s.close()

    log("")
    log("=== 迁移完成：共复制 %d 行 ===" % total)
    log("MySQL 连接: host=%s port=%s db=%s user=%s pwd=%s" % (HOST, PORT, DB, USER, USER_PWD))


if __name__ == "__main__":
    main()
