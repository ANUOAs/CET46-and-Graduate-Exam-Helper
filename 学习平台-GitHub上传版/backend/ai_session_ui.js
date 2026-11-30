/* ============================================================
 * AI 会话增强模块（ai_session_ui.js）
 * 1) 退出登录后重新登录 → 进入 AI 助手时自动新建一条对话并置顶
 * 2) 每条对话在用户发出第一句提问后，自动生成概括标题（便于检索）
 * 3) 兼容旧数据：加载列表时给「新对话」补上总结标题
 * 4) 标题即时刷新：首问概括后立刻写回列表，无需手动刷新页面
 * 5) 会话列表展示「任务 (N)」与相对时间（刚刚 / N分钟前 / N小时前 / N天前）
 *
 * 说明：本脚本不改动 Vue 打包产物，只在运行时增强；
 *      通过 __LPDB__ 暴露的内存库/保存钩子与本地 API 路由协作。
 *      后端 8000 平台的等价逻辑在 app/routers/ai.py 中同步实现。
 * ============================================================ */
(function () {
  if (window.__AI_SESSION_UI_PATCHED__) return;
  window.__AI_SESSION_UI_PATCHED__ = true;

  var FLAG_NEW = 'lp_ai_need_new_session';   // 退出登录后置 1，进入 AI 页消费
  var STYLE_ID = 'ai-session-ui-css';

  function LP() { return window.__LPDB__; }
  function db() { var p = LP(); return p && p.db ? p.db() : null; }
  function nowISO() { return new Date().toISOString(); }
  function nextId(arr) {
    var max = 0;
    (arr || []).forEach(function (x) { var n = Number(x.id) || 0; if (n > max) max = n; });
    return max + 1;
  }
  function curUserId() {
    try {
      var u = JSON.parse(localStorage.getItem('lp_user') || 'null') || {};
      return ({ admin: 1, teacher: 2, student: 3 })[u.username] || Number(u.id) || 3;
    } catch (e) { return 3; }
  }

  /* ---------- 首问概括：把第一句提问压成短标题 ---------- */
  function summarizeTitle(text) {
    var s = String(text == null ? '' : text).replace(/\s+/g, ' ').trim();
    s = s.replace(/^(帮我|麻烦帮我|请问一下|请问|问一下|我想问|我想知道|请教|求助|帮我一下|给我)[，,：: ]*/, '');
    s = s.replace(/[?？!！。.,，、~～；;：:]+$/g, '');
    s = s.replace(/[？?！!]/g, '');
    s = s.trim();
    if (s.length > 18) s = s.slice(0, 18) + '…';
    return s || '新对话';
  }

  /* ---------- 捕获「退出登录」：删除 lp_token 时打标记 ---------- */
  var origRemove = Storage.prototype.removeItem;
  Storage.prototype.removeItem = function (key) {
    if (key === 'lp_token') {
      try { localStorage.setItem(FLAG_NEW, '1'); } catch (e) {}
    }
    return origRemove.apply(this, arguments);
  };

  /* ---------- 拦截本地 API：新建对话 + 首问概括 ---------- */
  function patchRoute() {
    var p = LP();
    if (!p || !p.route || p.__aiSessionRoutePatched) return;
    var orig = p.route;
    p.route = function (path, method, params, body) {
      var m = String(path || '');

      // 进入 AI 页加载会话列表：若标记存在，先自动新建一条空对话
      if (m === '/ai/sessions' && (method || 'GET') === 'GET') {
        var need = false;
        try { need = localStorage.getItem(FLAG_NEW) === '1'; } catch (e) {}
        var d = db();
        if (need && d && d.sessions) {
          try { localStorage.removeItem(FLAG_NEW); } catch (e) {}
          var existed = d.sessions.filter(function (s) {
            return s.user_id === curUserId() && s.title === '新对话' && !d.messages.some(function (x) {
              return x.session_id === s.id;
            });
          });
          if (!existed.length) {
            d.sessions.push({
              id: nextId(d.sessions), user_id: curUserId(),
              title: '新对话', created_at: nowISO()
            });
            if (p.save) p.save();
          }
        }
        // 兼容旧数据：给已有聊天记录但仍叫「新对话」的会话补上总结标题
        if (d && d.sessions && d.messages) {
          var fixed = false;
          d.sessions.forEach(function (s) {
            if (s.title === '新对话' || !s.title) {
              var first = d.messages.filter(function (x) {
                return x.session_id === s.id && x.role === 'user';
              }).sort(function (a, b) {
                return String(a.created_at || '').localeCompare(String(b.created_at || ''));
              })[0];
              if (first && first.content) { s.title = summarizeTitle(first.content); fixed = true; }
            }
          });
          if (fixed && p.save) p.save();
        }
      }

      // 发消息：若是该会话第一句提问，用其内容概括标题
      var mm = m.match(/^\/ai\/sessions\/(\d+)\/messages$/);
      if (mm && (method || 'GET') === 'POST' && body && body.content) {
        var d2 = db();
        if (d2 && d2.sessions && d2.messages) {
          var sid = parseInt(mm[1], 10);
          var sess = d2.sessions.filter(function (s) { return s.id === sid; })[0];
          var hasUser = d2.messages.some(function (x) {
            return x.session_id === sid && x.role === 'user';
          });
          if (sess && !hasUser && (sess.title === '新对话' || !sess.title)) {
            sess.title = summarizeTitle(body.content);
            if (p.save) p.save();
            // 首问概括后立刻刷新列表标题，无需用户手动刷新页面
            setTimeout(enhanceList, 260);
          }
        }
      }

      var res = orig.apply(this, arguments);

      // 让列表按创建时间倒序（新对话在最前，前端默认选中第一条）
      if (m === '/ai/sessions' && (method || 'GET') === 'GET' && res && Array.isArray(res.data)) {
        res.data.sort(function (a, b) {
          return String(b.created_at || '').localeCompare(String(a.created_at || ''));
        });
      }
      return res;
    };
    p.__aiSessionRoutePatched = true;
  }

  /* ---------- 相对时间 ---------- */
  function relTime(iso) {
    if (!iso) return '';
    var t = Date.parse(iso);
    if (isNaN(t)) return '';
    var diff = Date.now() - t;
    if (diff < 0) return '刚刚';
    var min = Math.floor(diff / 60000);
    if (min < 1) return '刚刚';
    if (min < 60) return min + '分钟前';
    var h = Math.floor(min / 60);
    if (h < 24) return h + '小时前';
    var d = Math.floor(h / 24);
    if (d < 7) return d + '天前';
    if (d < 30) return Math.floor(d / 7) + '周前';
    return new Date(t).toLocaleDateString('zh-CN');
  }

  /* ---------- 样式 ---------- */
  function injectCSS() {
    if (document.getElementById(STYLE_ID)) return;
    var st = document.createElement('style');
    st.id = STYLE_ID;
    st.textContent =
      '.sessions .session-item{display:flex;align-items:center;justify-content:space-between;gap:8px;}' +
      '.sessions .session-item .sess-title{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;}' +
      '.sessions .sess-time{margin-left:auto;font-size:12px;color:#909399;white-space:nowrap;flex:0 0 auto;}' +
      '.sessions .sess-count{font-weight:600;color:#409eff;}';
    (document.head || document.documentElement).appendChild(st);
  }

  /* ---------- 列表增强：任务 (N) + 最新标题 + 相对时间 ---------- */
  function enhanceList() {
    var card = document.querySelector('.sessions');
    if (!card) return;
    var d = db();
    var all = (d && d.sessions) ? d.sessions : [];
    var mine = all.filter(function (s) { return s.user_id === curUserId(); })
      .sort(function (a, b) { return String(b.created_at || '').localeCompare(String(a.created_at || '')); });
    var byId = {};
    mine.forEach(function (s) { byId[String(s.id)] = s; });

    var head = card.querySelector('.card-head span');
    if (head) {
      var txt = String(head.textContent || '');
      var want = '对话记录 · 任务 (' + mine.length + ')';
      if (txt !== want) head.textContent = want;
    }
    var items = card.querySelectorAll('.session-item');
    if (!items.length) return;
    // 列表项数量变化时（新增/删除会话），重新按索引绑定 sid，避免错位
    if (card.getAttribute('data-ai-count') !== String(items.length)) {
      card.setAttribute('data-ai-count', String(items.length));
      items.forEach(function (it) { it.removeAttribute('data-ai-sid'); });
    }
    items.forEach(function (it, i) {
      var sid = it.getAttribute('data-ai-sid');
      if (!sid && mine[i]) {
        sid = String(mine[i].id);
        it.setAttribute('data-ai-sid', sid);
      }
      var s = byId[sid] || mine[i];

      var title = it.querySelector('.sess-title');
      var tm = it.querySelector('.sess-time');
      if (!title || !tm) {
        if (!title) {
          title = document.createElement('span');
          title.className = 'sess-title';
          while (it.firstChild && !(it.firstChild.classList && it.firstChild.classList.contains('sess-time'))) {
            title.appendChild(it.firstChild);
          }
          it.insertBefore(title, it.firstChild);
        }
        if (!tm) {
          tm = document.createElement('span');
          tm.className = 'sess-time';
          it.appendChild(tm);
        }
      }
      // 关键：把数据层的最新标题实时同步到 DOM（首问概括后无需刷新即可看到）
      if (s && s.title) {
        var wantTitle = String(s.title);
        if (title.textContent !== wantTitle) title.textContent = wantTitle;
      }
      tm.textContent = s ? relTime(s.created_at) : '';
    });
  }

  /* ---------- 启动：劫持 __LPDB__ 挂载瞬间，避免与组件 mount 竞态 ---------- */
  function onLPDBReady(p) {
    patchRoute();
    injectCSS();
    enhanceList();
  }

  var lpdbValue = window.__LPDB__;
  if (lpdbValue && lpdbValue.route) {
    onLPDBReady(lpdbValue);
  } else {
    // 定义 setter：bundle 执行 window.__LPDB__ = LPDB 时立刻拿到对象并打补丁
    try {
      Object.defineProperty(window, '__LPDB__', {
        configurable: true,
        enumerable: true,
        get: function () { return lpdbValue; },
        set: function (v) {
          lpdbValue = v;
          if (v && v.route) onLPDBReady(v);
        }
      });
    } catch (e) {
      // 极端情况下 defineProperty 失败，退回轮询
      var tries = 0;
      var boot = setInterval(function () {
        tries++;
        if (LP() && LP().route) { clearInterval(boot); onLPDBReady(LP()); }
        else if (tries > 400) clearInterval(boot);
      }, 20);
    }
  }

  setInterval(function () { injectCSS(); enhanceList(); }, 400);
  document.addEventListener('DOMContentLoaded', function () { injectCSS(); enhanceList(); });
})();
