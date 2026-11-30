/* ============================================================
 * AI 会话增强模块 · 真实后端版（ai_session_web.js）
 * 适用：多人共享版（http + 8000 后端 + MySQL/SQLite），走 fetch
 * 单机版（file: + LPDB）由 ai_session_ui.js 负责，本模块对 fetch 无副作用。
 *
 * 功能：
 * 1) 退出登录 → 重新登录 → 进入 AI 助手时自动新建一条对话并置顶
 * 2) 每条对话首问后自动生成总结标题（后端 ai.py 已实现，本模块负责即时刷新展示）
 * 3) 列表显示「对话记录 · 任务 (N)」+ 相对时间，标题实时同步
 * ============================================================ */
(function () {
  if (window.__AI_SESSION_WEB_PATCHED__) return;
  window.__AI_SESSION_WEB_PATCHED__ = true;

  var FLAG_NEW = 'lp_ai_need_new_session';
  var STYLE_ID = 'ai-session-web-css';
  var BASE = '/api/v1';
  var sessionCache = [];   // 最近一次 GET /ai/sessions 的数据快照

  function token() { return localStorage.getItem('lp_token') || ''; }

  /* ---------- 捕获退出登录 ---------- */
  var origRemove = Storage.prototype.removeItem;
  Storage.prototype.removeItem = function (key) {
    if (key === 'lp_token') {
      try { localStorage.setItem(FLAG_NEW, '1'); } catch (e) {}
    }
    return origRemove.apply(this, arguments);
  };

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

  function authHeaders() {
    return { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token() };
  }

  /* ---------- 拦截 fetch ---------- */
  var origFetch = window.fetch;
  if (typeof origFetch !== 'function') return;

  function cacheFrom(res) {
    try {
      res.clone().json().then(function (data) {
        if (data && Array.isArray(data.data)) {
          sessionCache = data.data.slice().sort(function (a, b) {
            return String(b.created_at || '').localeCompare(String(a.created_at || ''));
          });
          enhanceList();
        }
      }).catch(function () {});
    } catch (e) {}
  }
  function postNewSession(self) {
    return origFetch.call(self, BASE + '/ai/sessions', {
      method: 'POST', headers: authHeaders(),
      body: JSON.stringify({ title: '新对话' })
    });
  }

  window.fetch = function (input, init) {
    var url = (typeof input === 'string') ? input : (input && input.url) || '';
    var method = ((init && init.method) || (input && input.method) || 'GET').toUpperCase();
    var full = String(url);
    var isSessionsGet = full.indexOf(BASE + '/ai/sessions') >= 0 && method === 'GET' &&
      !/\/ai\/sessions\/\d/.test(full);
    var isMessagesPost = /\/ai\/sessions\/\d+\/messages/.test(full) && method === 'POST';

    var self = this;
    var args = arguments;

    // 进入 AI 页加载会话列表：若标记存在，先自动新建一条空对话，再重新拉取列表
    if (isSessionsGet) {
      var need = false;
      try { need = localStorage.getItem(FLAG_NEW) === '1'; } catch (e) {}
      if (need) {
        try { localStorage.removeItem(FLAG_NEW); } catch (e) {}
        return origFetch.apply(self, args).then(function (res) {
          return res.clone().json().then(function (data) {
            var list = (data && data.data) || [];
            var hasEmpty = list.some(function (s) { return s.title === '新对话' || !s.title; });
            if (!hasEmpty) {
              // 新建后重新 GET，确保 Vue 拿到含新会话的最新列表
              return postNewSession(self).then(function () {
                return origFetch.apply(self, args).then(function (res2) {
                  cacheFrom(res2);
                  return res2;
                });
              }).catch(function () { cacheFrom(res); return res; });
            }
            cacheFrom(res);
            return res;
          }).catch(function () { cacheFrom(res); return res; });
        });
      }
    }

    return origFetch.apply(self, args).then(function (res) {
      // 缓存会话列表数据，供 DOM 增强读取最新标题
      if (isSessionsGet) cacheFrom(res);
      // 发消息后：后端已概括标题；稍等后端提交后重新拉列表刷新展示
      if (isMessagesPost) {
        setTimeout(function () {
          origFetch.call(self, BASE + '/ai/sessions', { headers: authHeaders() })
            .then(function (r) { return r.json(); })
            .then(function (data) {
              if (data && Array.isArray(data.data)) {
                sessionCache = data.data.slice().sort(function (a, b) {
                  return String(b.created_at || '').localeCompare(String(a.created_at || ''));
                });
                enhanceList();
              }
            }).catch(function () {});
        }, 260);
      }
      return res;
    });
  };

  /* ---------- 样式 ---------- */
  function injectCSS() {
    if (document.getElementById(STYLE_ID)) return;
    var st = document.createElement('style');
    st.id = STYLE_ID;
    st.textContent =
      '.sessions .session-item{display:flex;align-items:center;justify-content:space-between;gap:8px;}' +
      '.sessions .session-item .sess-title{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;}' +
      '.sessions .sess-time{margin-left:auto;font-size:12px;color:#909399;white-space:nowrap;flex:0 0 auto;}';
    (document.head || document.documentElement).appendChild(st);
  }

  /* ---------- 列表增强 ---------- */
  function enhanceList() {
    var card = document.querySelector('.sessions');
    if (!card || !sessionCache.length) return;
    var head = card.querySelector('.card-head span') || card.querySelector('.el-card__header span');
    if (head) {
      var want = '对话记录 · 任务 (' + sessionCache.length + ')';
      if (String(head.textContent || '') !== want) head.textContent = want;
    }
    var items = card.querySelectorAll('.session-item');
    if (!items.length) return;
    if (card.getAttribute('data-ai-web-count') !== String(items.length)) {
      card.setAttribute('data-ai-web-count', String(items.length));
      items.forEach(function (it) { it.removeAttribute('data-ai-web-sid'); });
    }
    items.forEach(function (it, i) {
      var s = sessionCache[i];
      if (!s) return;
      var sid = it.getAttribute('data-ai-web-sid');
      if (!sid) {
        // 用标题匹配缓存项，绑定 sid
        var raw = (it.textContent || '').trim();
        var match = sessionCache.filter(function (x) { return x.title === raw; })[0] || s;
        sid = String(match.id);
        it.setAttribute('data-ai-web-sid', sid);
      }
      var data = sessionCache.filter(function (x) { return String(x.id) === sid; })[0] || s;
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
      if (data.title && title.textContent !== String(data.title)) title.textContent = String(data.title);
      tm.textContent = relTime(data.created_at);
    });
  }

  injectCSS();
  setInterval(function () { injectCSS(); enhanceList(); }, 400);
  document.addEventListener('DOMContentLoaded', function () { injectCSS(); enhanceList(); });
})();
