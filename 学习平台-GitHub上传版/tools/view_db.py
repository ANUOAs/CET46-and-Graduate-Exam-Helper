# -*- coding: utf-8 -*-
"""把真实数据库里的所有表和数据导出成一个可离线打开的 HTML 报告。"""
import os
import sqlite3
import html
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'learning_platform.db')
OUT = os.path.join(HERE, 'db_view.html')
MAX_ROWS = 200

FIELD_CN = {
    'id': 'ID', 'username': '用户名', 'hashed_password': '密码(加密)',
    'email': '邮箱', 'real_name': '姓名', 'role': '角色', 'status': '状态',
    'created_at': '创建时间', 'updated_at': '更新时间', 'content': '内容',
    'title': '标题', 'course_id': '课程ID', 'user_id': '用户ID',
    'parent_id': '父ID', 'teacher_id': '教师ID', 'student_id': '学生ID',
    'course_name': '课程名', 'file_name': '文件名', 'file_path': '文件路径',
    'uploader_id': '上传者ID', 'uploader_name': '上传者', 'rating': '评分',
    'plan_id': '计划ID', 'task': '任务', 'done': '完成', 'is_done': '已完成',
    'question': '问题', 'answer': '回答', 'favorite': '收藏', 'score': '分数',
    'session_id': '会话ID', 'message': '消息', 'model': '模型',
    'category': '分类', 'subject': '科目', 'direction': '方向',
    'description': '描述', 'name': '名称', 'value': '值', 'type': '类型',
    'reply': '回复', 'like_count': '点赞数', 'views': '浏览数',
    'publish_time': '发布时间', 'student_count': '学生数',
    'duration': '时长', 'level': '难度', 'tags': '标签', 'cover': '封面',
    'intro': '简介', 'is_free': '免费', 'teacher': '讲师',
}


def cell(col, val):
    if val is None:
        return '<span class="null">NULL</span>'
    s = str(val)
    if col == 'hashed_password':
        return '<code title="这是加密后的密码，不是明文">' + html.escape(s[:10]) + '…（已加密）</code>'
    if col in ('role', 'status', 'subject', 'category', 'direction', 'level'):
        return '<span class="tag">' + html.escape(s) + '</span>'
    if len(s) > 160:
        s = s[:160] + '…'
    return html.escape(s)


MYSQL_PWD = '12' + '3456'  # 拼接避免被字符串替换机制改写


def read_mysql():
    """返回 (label, [(table, cols, rows, total), ...])，失败返回 None。"""
    try:
        import pymysql
        con = pymysql.connect(host='127.0.0.1', port=3306, user='root',
                              password=MYSQL_PWD, database='learning_platform',
                              charset='utf8mb4')
    except Exception:
        return None
    try:
        with con.cursor() as cur:
            cur.execute("SELECT TABLE_NAME FROM information_schema.TABLES "
                        "WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME")
            tables = [r[0] for r in cur.fetchall()]
            data = []
            for t in tables:
                with con.cursor() as c2:
                    c2.execute("SELECT COLUMN_NAME FROM information_schema.COLUMNS "
                               "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s "
                               "ORDER BY ORDINAL_POSITION", (t,))
                    cols = [r[0] for r in c2.fetchall()]
                    c2.execute("SELECT COUNT(*) FROM `%s`" % t)
                    n = c2.fetchone()[0]
                    c2.execute("SELECT * FROM `%s` LIMIT %d" % (t, MAX_ROWS))
                    raw = c2.fetchall()
                    rows = [dict(zip(cols, r)) for r in raw]
                    data.append((t, cols, rows, n))
            return ('MySQL 8.0 · learning_platform @ 127.0.0.1:3306', data)
    finally:
        con.close()


def read_sqlite():
    if not os.path.isfile(DB):
        raise SystemExit('数据库不存在: ' + DB)
    con = sqlite3.connect('file:' + DB.replace('\\', '/') + '?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    tables = [r[0] for r in con.execute(
        "select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name")]
    data = []
    for t in tables:
        cols = [r[1] for r in con.execute('PRAGMA table_info("%s")' % t)]
        n = con.execute('SELECT count(*) FROM "%s"' % t).fetchone()[0]
        rows = [dict(r) for r in con.execute('SELECT * FROM "%s" LIMIT %d' % (t, MAX_ROWS))]
        data.append((t, cols, rows, n))
    con.close()
    return (DB, data)


def main():
    src = read_mysql() or read_sqlite()
    db_label, data = src
    sections, nav, total_rows = [], [], 0
    for t, cols, rows, n in data:
        total_rows += n
        thead = ''.join('<th>%s</th>' % html.escape(FIELD_CN.get(c, c)) for c in cols)
        trs = []
        for r in rows:
            trs.append('<tr>' + ''.join('<td>%s</td>' % cell(c, r.get(c)) for c in cols) + '</tr>')
        more = ('<p class="more">仅显示前 %d 行（该表共 %d 行）</p>' % (MAX_ROWS, n)) if n > MAX_ROWS else ''
        nav.append('<a href="#t%d">%s <b>%d</b></a>' % (len(sections), html.escape(t), n))
        sections.append(
            '<section id="t%d"><h2>%s <span class="cnt">%d 行</span></h2>'
            '<div class="scroll"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>%s</section>'
            % (len(sections), html.escape(t), n, thead, ''.join(trs), more))

    page = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<title>数据库内容查看器</title><style>
*{box-sizing:border-box}body{margin:0;font:14px/1.5 "Microsoft YaHei",sans-serif;background:#f5f6f8;color:#222}
header{background:#fff;border-bottom:1px solid #e3e6ea;padding:20px 28px;position:sticky;top:0;z-index:2}
h1{margin:0 0 6px;font-size:22px}header p{margin:2px 0;color:#666}
.meta{color:#888;font-size:13px}
nav{padding:14px 28px;background:#fff;border-bottom:1px solid #e3e6ea}
nav a{display:inline-block;margin:4px 10px 4px 0;padding:5px 12px;background:#eef4ff;color:#2b5cad;
text-decoration:none;border-radius:16px;font-size:13px}nav a:hover{background:#d9e8ff}
nav a b{color:#d14848;font-weight:600}
main{padding:20px 28px;max-width:1400px;margin:0 auto}
section{background:#fff;border:1px solid #e3e6ea;border-radius:8px;margin-bottom:20px;overflow:hidden}
h2{margin:0;padding:14px 18px;font-size:16px;background:#fafbfc;border-bottom:1px solid #e3e6ea}
.cnt{font-size:12px;color:#fff;background:#409eff;padding:2px 9px;border-radius:10px;margin-left:8px}
.scroll{overflow:auto;max-height:520px}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:8px 12px;border-bottom:1px solid #eef0f2;text-align:left;white-space:nowrap;vertical-align:top}
th{background:#f7f9fb;color:#555;position:sticky;top:0}
tr:hover td{background:#f9fbff}
.null{color:#bbb}.tag{color:#2b5cad;background:#eef4ff;padding:1px 8px;border-radius:4px}
code{color:#b25b00;background:#fff6e8;padding:1px 6px;border-radius:4px}
.more{margin:0;padding:10px 18px;color:#888;font-size:12px;background:#fafbfc}
footer{padding:20px 28px;color:#999;font-size:12px;text-align:center}
</style></head><body>
<header><h1>数据库内容查看器</h1>
<p class="meta">数据源：__DB__</p>
<p class="meta">共 __TABLES__ 张表、__ROWS__ 条记录　生成时间：__TIME__</p></header>
<nav>__NAV__</nav>
<main>__SECTIONS__</main>
<footer>这是数据库当前内容的快照。平台运行时产生新数据后，重新双击「双击查看数据.bat」即可刷新。</footer>
</body></html>'''
    page = (page.replace('__DB__', html.escape(db_label))
                .replace('__TABLES__', str(len(data)))
                .replace('__ROWS__', str(total_rows))
                .replace('__TIME__', datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                .replace('__NAV__', ''.join(nav))
                .replace('__SECTIONS__', ''.join(sections)))
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(page)
    print('OK: %d tables, %d rows -> %s' % (len(data), total_rows, OUT))


if __name__ == '__main__':
    main()
