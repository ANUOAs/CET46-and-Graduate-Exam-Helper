# -*- coding: utf-8 -*-
"""把「作业帮式答案排版 + 真 AI 接管」注入到网页里，每次构建直接覆盖桌面成品。

用法：  python build_ai_ui.py

生成/更新的文件（桌面始终只有一份网页，重复运行原地覆盖，不留旧版本）：
  deploy/ai_console.html                        （AI 试验台，幂等）
  deploy/web/index.html                         （完整平台 8000，幂等）
  C:/Users/<当前用户>/Desktop/学习平台-双击打开.html   （唯一桌面成品，打开即首页）
  C:/Users/<当前用户>/Desktop/学习平台-AI-双击打开.bat （由工程备份同步覆盖）

工程内同时留一份成品/脚本备份，桌面文件被系统清理时可一键补回：
  教育平台/学习平台-AI助手(双击打开)-工程备份.html
  教育平台/学习平台-AI-双击打开-工程备份.bat

只新增/替换带 WB_AI_UI 标记的代码块，重复运行不会叠加。
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BEGIN = "<!-- WB_AI_UI_BEGIN -->"
END = "<!-- WB_AI_UI_END -->"

with open(os.path.join(HERE, "ai_answer_ui.js"), "r", encoding="utf-8") as f:
    UI_JS = f.read().strip()

with open(os.path.join(HERE, "ai_plan_wizard.js"), "r", encoding="utf-8") as f:
    WIZARD_JS = f.read().strip()

with open(os.path.join(HERE, "ai_extra_modules.js"), "r", encoding="utf-8") as f:
    EXTRA_JS = f.read().strip()

with open(os.path.join(HERE, "ai_plan_table.js"), "r", encoding="utf-8") as f:
    TABLE_JS = f.read().strip()

with open(os.path.join(HERE, "ai_session_ui.js"), "r", encoding="utf-8") as f:
    SESSION_JS = f.read().strip()

with open(os.path.join(HERE, "ai_session_web.js"), "r", encoding="utf-8") as f:
    SESSION_WEB_JS = f.read().strip()

with open(os.path.join(HERE, "comment_delete_desktop.js"), "r", encoding="utf-8") as f:
    COMMENT_DELETE_JS = f.read().strip()

with open(os.path.join(HERE, "ownership_desktop.js"), "r", encoding="utf-8") as f:
    OWNERSHIP_JS = f.read().strip()

# 网页真实课程目录（id 与 #/course/:id 一致）：注入给计划表与向导，
# 保证 AI 服务没启动时兜底目录也是用户选的课，而不是演示库里唯一的四级课。
with open(os.path.join(HERE, "course_catalog.json"), "r", encoding="utf-8") as f:
    CATALOG_DATA = json.load(f)
CATALOG_JS = ("<script>window.__LP_COURSE_CATALOG__=" +
              json.dumps(CATALOG_DATA, ensure_ascii=False, separators=(",", ":")) +
              ";</script>")
# 完整平台（8000）的网页不在 AI 服务同源下，显式指向本机 / 局域网 8020；
# 单文件双击版不设这个变量，file:// 连 8020、网址版同源连当前域名。
WEB_AI_BASE = ("<script>window.__AI_BASE__=location.protocol+'//'+" +
               "(location.hostname||'127.0.0.1')+':8020';</script>")


def block(inner: str) -> str:
    return BEGIN + "\n" + inner.strip() + "\n" + END


def inject(html: str, inner: str, anchor: str = "</head>") -> str:
    """替换旧标记块；没有标记就插在 anchor 之前。"""
    if BEGIN in html and END in html:
        a = html.index(BEGIN)
        b = html.index(END, a) + len(END)
        return html[:a] + block(inner) + html[b:]
    if anchor not in html:
        raise RuntimeError("找不到注入锚点 " + anchor)
    return html.replace(anchor, block(inner) + "\n  " + anchor, 1)


# ---------------------------------------------------------------------------
# 1) AI 试验台：注入共享排版，并让答案容器走富文本渲染
# ---------------------------------------------------------------------------
def patch_console(path: str) -> None:
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()
    s = inject(s, "<script>\n" + UI_JS + "\n</script>")
    old_div = "'<div class=\"chat\">' + esc(text) + '</div>' +"
    if old_div in s:
        s = s.replace(old_div, "'<div class=\"chat\" data-ai-rich>' + esc(text) + '</div>' +", 1)
    old_tail = '    $("c-input").value = "";'
    if old_tail in s and "AIAnswerUI.enhanceAll()" not in s:
        s = s.replace(old_tail,
                      '    if (window.AIAnswerUI) window.AIAnswerUI.enhanceAll();\n' + old_tail, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print("[ok] ai_console.html  富文本答案已注入")


# ---------------------------------------------------------------------------
# 2) 完整平台（8000）：共享排版 + 可选自动登录 + 首次进入学习计划向导
# ---------------------------------------------------------------------------
WEB_LOGIN = """
<script>
/* 一键演示：仅当 URL 带 ?autologin=1 且尚未登录时，自动用 student 账号登录。
   正常访问不受影响，也不改变后端任何鉴权逻辑。 */
(function(){
  try {
    if (new URLSearchParams(location.search).get('autologin') !== '1') return;
    if (localStorage.getItem('lp_token')) return;
    fetch('/api/v1/auth/login', {method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({username:'student', password:'student123'})})
      .then(function(r){ return r.json(); })
      .then(function(j){
        if (j && j.data && j.data.access_token) {
          localStorage.setItem('lp_token', j.data.access_token);
          localStorage.setItem('lp_user', JSON.stringify(j.data.user));
          location.reload();
        }
      }).catch(function(){});
  } catch (e) {}
})();
</script>
"""


def patch_web(path: str) -> None:
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()
    s = inject(s, CATALOG_JS + "\n" + WEB_AI_BASE + "\n" + WEB_LOGIN +
               "\n<script>\n" + UI_JS + "\n</script>" +
               "\n<script>\n" + WIZARD_JS + "\n</script>" +
               "\n<script>\n" + EXTRA_JS + "\n</script>" +
               "\n<script>\n" + TABLE_JS + "\n</script>" +
               "\n<script>\n" + SESSION_JS + "\n</script>" +
               "\n<script>\n" + SESSION_WEB_JS + "\n</script>")
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print("[ok] web/index.html   富文本 + 自动登录 + 计划向导 + 批改/报告/计划表 + AI会话增强 已注入")


# ---------------------------------------------------------------------------
# 3) 桌面双击版：真 AI 接管 + 自动登录 + 首次计划向导 + 富文本答案
#    右上角原来的「已连接真实 AI」状态条与答疑风格下拉，已收进弹窗统一设置，
#    这里只保留一个极小的「AI 设置」入口（由 ai_plan_wizard.js 创建）。
# ---------------------------------------------------------------------------
DESKTOP_HEAD = """
<script>
/* ================= 真 AI 接管（双击版网页专用） =================
 * 原页面的 AI 会话走 localStorage 模拟回复；这里把它改接到本地真实
 * AI 服务 127.0.0.1:8020/ai/chat（真实 SQLite 画像 + DeepSeek）。
 * 其余课程/计划/社区功能仍由页面自带的本地数据库提供，不影响原有体验。
 * AI 服务没启动时自动回退到页面原来的演示回复，不会白屏或报错。
 * =============================================================== */
(function(){
  var AI_BASE = (location.protocol === 'file:' ? 'http://127.0.0.1:8020' : location.origin);
  var CFG = { base: AI_BASE, token:'demo-token' };
  window.__AI_STYLE__ = '';
  window.__AI_MODEL__ = '';

  // 状态显示交给首次计划向导（弹窗内的状态条 + 右上角小胶囊）
  function setStatus(ok, model){
    if (window.AIPlanWizard && window.AIPlanWizard.setStatus)
      window.AIPlanWizard.setStatus(ok, model);
  }
  window.__AI_STATUS__ = setStatus;

  window.__REAL_AI_HOOK__ = async function(path, body, localRes){
    var m = String(path).match(/^\\/ai\\/sessions\\/(\\d+)\\/messages$/);
    if (!m) return null;
    var sid = parseInt(m[1], 10);
    var uid = 3;
    try {
      var u = JSON.parse(localStorage.getItem('lp_user') || 'null') || {};
      uid = ({admin:1, teacher:2, student:3})[u.username] || 3;
    } catch (e) {}

    var db = (window.__LPDB__ && window.__LPDB__.db) ? window.__LPDB__.db() : null;
    var hist = [];
    if (db && db.messages) {
      var arr = db.messages.filter(function(x){ return x.session_id == sid; });
      // 去掉 LPDB 刚写入的那条模拟回复，只把真实历史传给模型（多轮对话）
      if (arr.length && arr[arr.length-1].role === 'assistant') arr = arr.slice(0, -1);
      hist = arr.slice(-10).map(function(x){
        return {role: x.role, content: String(x.content || '')};
      });
    }
    if (!hist.length) hist = [{role:'user', content:String((body||{}).content || '')}];

    var payload = JSON.stringify({user_id: uid, messages: hist,
                                  course_id: 1, style: window.__AI_STYLE__ || null,
                                  model: window.__AI_MODEL__ || null});
    try {
      var resp;
      try {
        resp = await fetch(CFG.base + '/ai/chat', {
          method:'POST',
          headers:{'Content-Type':'application/json', 'Authorization':'Bearer ' + CFG.token},
          body: payload});
      } catch (e) {
        // 服务刚启动、网页先打开时重试一次，避免误回退到演示回复
        await new Promise(function(r){ setTimeout(r, 1800); });
        resp = await fetch(CFG.base + '/ai/chat', {
          method:'POST',
          headers:{'Content-Type':'application/json', 'Authorization':'Bearer ' + CFG.token},
          body: payload});
      }
      var j = await resp.json();
      var text = j.content || j.answer || (j.data && j.data.answer);
      if (!text) throw new Error('AI 服务未返回内容');
      // 回写本地会话，刷新页面后历史里仍是真实回答
      if (db && db.messages && window.__LPDB__.save) {
        for (var i = db.messages.length - 1; i >= 0; i--) {
          if (db.messages[i].session_id == sid && db.messages[i].role === 'assistant') {
            db.messages[i].content = text; break;
          }
        }
        window.__LPDB__.save();
      }
      setStatus(true, j._meta && j._meta.model);
      return {code:0, message:'success', data:{answer:text}};
    } catch (e) {
      setStatus(false, String((e && e.message) || e));
      return null;  // 回退到页面原有的本地演示回复
    }
  };

  // 自动登录演示学生账号（只在没有登录态时），打开就能用 AI 工具
  try {
    if (!localStorage.getItem('lp_user')) {
      localStorage.setItem('lp_token', 'local-token-3-ai');
      localStorage.setItem('lp_user', JSON.stringify({
        id:3, username:'student', role:'student',
        real_name:'演示学生', status:true
      }));
    }
  } catch (e) {}
  // 默认落在首页：不再强制跳进 AI 工具页。
  // 用户自己点「学习计划」时，首次进入才会弹 AI 定制向导。
  if (!location.hash || location.hash === '#') {
    location.hash = '#/';
  }

})();
</script>
"""


def patch_desktop(src: str, dst: str) -> None:
    with open(src, "r", encoding="utf-8") as f:
        s = f.read()

    # (a) 头部注入：真 AI 钩子 + 共享排版 + 首次进入学习计划向导
    s = inject(s, CATALOG_JS + "\n" + DESKTOP_HEAD + "\n<script>\n" + UI_JS + "\n</script>" +
               "\n<script>\n" + WIZARD_JS + "\n</script>" +
               "\n<script>\n" + EXTRA_JS + "\n</script>" +
               "\n<script>\n" + TABLE_JS + "\n</script>" +
               "\n<script>\n" + SESSION_JS + "\n</script>" +
               "\n<script>\n" + COMMENT_DELETE_JS + "\n</script>" +
               "\n<script>\n" + OWNERSHIP_JS + "\n</script>")

    # (b) 让 k8（统一请求入口）在 AI 发消息后等待真实 AI 结果
    old = ";return res}catch(ex){throw ex instanceof Error?ex:Error(String(ex))}}"
    new = (";var _ai=window.__REAL_AI_HOOK__?"
           "await window.__REAL_AI_HOOK__(e,r||{},res):null;if(_ai)return _ai;"
           "return res}catch(ex){throw ex instanceof Error?ex:Error(String(ex))}}")
    if new in s:
        pass  # 已注入
    elif old in s:
        s = s.replace(old, new, 1)
    else:
        raise RuntimeError("找不到 k8 请求函数，桌面版结构可能已变化")

    # (c) 让 LPDB 暴露内存 db / save，便于把真实回答写回会话历史
    if "db: function () { return load(); }" not in s:
        key = "route: route,\n    reset:"
        if key not in s:
            raise RuntimeError("找不到 LPDB 返回对象")
        s = s.replace(key, "route: route,\n    db: function () { return load(); },\n"
                           "    save: save,\n    reset:", 1)

    with open(dst, "w", encoding="utf-8") as f:
        f.write(s)
    print("[ok] 桌面双击版      已生成：" + dst)


def patch_web_bundle(path: str) -> None:
    """修复已构建前端的 new URL('/api/v1/...') 缺少 base 的问题。

    原源码 const url = new URL(BASE + path) 在浏览器里会抛
    'Failed to construct URL: Invalid URL'，导致平台网页所有接口都调不通。
    源码已同步修正；这里给已构建的 bundle 打等价补丁（幂等）。
    """
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()
    pairs = [
        ("new URL(b8+e)", "new URL(b8+e,location.href)"),
        ("new URL(b8+`/upload`)", "new URL(b8+`/upload`,location.href)"),
    ]
    changed = 0
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
            changed += 1
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print("[ok] web/assets/*.js  URL base 已修复（%d 处，已修则跳过）" % changed)


def main() -> None:
    patch_console(os.path.join(HERE, "ai_console.html"))
    patch_web(os.path.join(HERE, "web", "index.html"))
    assets = os.path.join(HERE, "web", "assets")
    if os.path.isdir(assets):
        for name in os.listdir(assets):
            if name.startswith("index-") and name.endswith(".js"):
                patch_web_bundle(os.path.join(assets, name))

    home = os.path.expanduser("~")
    # 改进版默认写回「本文件夹」（包根目录），不再默认覆盖桌面原成品；
    # 需要旧工作流时显式 AI_OUT_DIR=~/Desktop。
    out_dir = os.getenv("AI_OUT_DIR") or os.path.abspath(os.path.join(HERE, "..", ".."))
    os.makedirs(out_dir, exist_ok=True)
    src = (os.getenv("AI_SRC_HTML")
           or os.path.join(out_dir, "学习平台-完整版(双击打开).html"))
    # 桌面文件被系统清理时，用工程内的源文件备份继续生成（备份随工程走，不会丢）
    backup = os.path.join(HERE, "_desktop_source_backup.html")
    if not os.path.exists(src) and os.path.exists(backup):
        src = backup
        print("[info] 桌面原网页不存在，改用工程内备份：" + backup)
    if not os.path.exists(src):
        print("[warn] 未找到桌面原网页，跳过双击版生成：" + src)
        return
    # 桌面只维护一份网页：每次构建直接覆盖同一个文件，不再生成别名副本，
    # 避免桌面上同时出现「新版」和「旧版」让人分不清该点哪个。
    dst = os.path.join(out_dir, "学习平台-双击打开.html")
    patch_desktop(src, dst)

    # 工程内同步留备份：桌面上次被系统清理过，随时可复制回来
    proj = os.path.abspath(os.path.join(HERE, ".."))
    shutil.copyfile(dst, os.path.join(proj, "学习平台-AI助手(双击打开)-工程备份.html"))

    # 启动脚本也从工程备份同步覆盖到桌面，保证 bat 和网页永远是同一代代码
    bat_src = os.path.join(proj, "学习平台-AI-双击打开-工程备份.bat")
    bat_dst = os.path.join(out_dir, "学习平台-AI-双击打开.bat")
    if os.path.exists(bat_src):
        shutil.copyfile(bat_src, bat_dst)
        print("[ok] 启动脚本          已同步：" + bat_dst)
    else:
        print("[warn] 工程内未找到 bat 备份：" + bat_src)
    print("[ok] 工程内成品备份 已同步")


if __name__ == "__main__":
    main()
