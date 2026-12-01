/* ============================================================
 * 评论删除增强 · 单机版（comment_delete_desktop.js）
 * 适用：双击打开 HTML（file: + 本地 LPDB），共享版走编译后的 Vue。
 *
 * 功能：用户可随时删除自己的评论/回复（管理员可删任意），
 *       删除顶层评论时级联删除其下回复。
 * ============================================================ */
(function () {
  if (window.__COMMENT_DELETE_DESKTOP__) return;
  window.__COMMENT_DELETE_DESKTOP__ = true;

  var STYLE_ID = 'comment-delete-css';
  var commentStore = {};   // courseId -> 扁平评论数组（含 id/user_id/parent_id）

  function LP() { return window.__LPDB__; }
  function db() { var p = LP(); return p && p.db ? p.db() : null; }
  function curUser() {
    try { return JSON.parse(localStorage.getItem('lp_user') || 'null') || {}; } catch (e) { return {}; }
  }
  function uid() { var u = curUser(); return Number(u.id || 0); }
  function isAdmin() { return curUser().role === 'admin'; }

  /* ---------- patch LPDB.route：加 DELETE 评论分支 ---------- */
  function patchRoute() {
    var p = LP();
    if (!p || !p.route || p.__commentDeletePatched) return;
    var orig = p.route;
    p.route = function (path, method, params, body) {
      var m = String(path || '');
      var d = db();
      method = method || 'GET';
      // DELETE /community/comments/{id}
      var dm = m.match(/^\/community\/comments\/(\d+)$/);
      if (dm && method === 'DELETE') {
        if (!d || !d.comments) return { code: 1, message: '评论库不可用' };
        var id = parseInt(dm[1], 10);
        var item = d.comments.filter(function (c) { return c.id === id; })[0];
        if (!item) return { code: 1, message: '评论不存在' };
        if (item.user_id !== uid() && !isAdmin()) {
          return { code: 1, message: '只有评论作者或管理员可以删除' };
        }
        var ids = [id];
        if (!item.parent_id) {
          d.comments.forEach(function (c) { if (c.parent_id === id) ids.push(c.id); });
        }
        d.comments = d.comments.filter(function (c) { return ids.indexOf(c.id) < 0; });
        if (p.save) p.save();
        return { code: 0, message: '评论已删除', data: { deleted: ids } };
      }
      // GET /community/comments/{courseId}：缓存评论数据供 DOM 加按钮
      var gm = m.match(/^\/community\/comments\/(\d+)$/);
      if (gm && method === 'GET') {
        var res = orig.apply(this, arguments);
        if (d && d.comments) {
          commentStore[gm[1]] = d.comments.filter(function (c) {
            return c.course_id === parseInt(gm[1], 10);
          }).map(function (c) {
            return { id: c.id, user_id: c.user_id, parent_id: c.parent_id, content: c.content };
          });
        }
        setTimeout(enhance, 60);
        return res;
      }
      return orig.apply(this, arguments);
    };
    p.__commentDeletePatched = true;
  }

  function injectCSS() {
    if (document.getElementById(STYLE_ID)) return;
    var st = document.createElement('style');
    st.id = STYLE_ID;
    st.textContent =
      '.comment-delete-btn{color:#f56c6c;cursor:pointer;font-size:13px;margin-left:auto;}' +
      '.comment-delete-btn:hover{color:#e64242;}' +
      '.reply-delete-btn{color:#f56c6c;cursor:pointer;font-size:12px;margin-left:10px;}';
    (document.head || document.documentElement).appendChild(st);
  }

  function canDelete(userId) {
    if (isAdmin()) return true;
    return userId != null && uid() && Number(userId) === uid();
  }

  function makeDeleteBtn(id, cls) {
    var b = document.createElement('span');
    b.className = cls;
    b.textContent = '删除';
    b.setAttribute('data-del-id', String(id));
    b.title = '删除评论';
    b.onclick = function (e) {
      e.stopPropagation();
      if (window.confirm('确定删除这条评论吗？删除后不可恢复。')) {
        var p = LP();
        if (!p) return;
        var res = p.route('/community/comments/' + id, 'DELETE');
        if (res && res.code === 0) {
          if (window.location.reload) window.location.reload();
        } else {
          window.alert((res && res.message) || '删除失败');
        }
      }
    };
    return b;
  }

  // 精确匹配：用「用户ID + 评论内容」在缓存里定位评论，避免同用户多条错位
  function matchMeta(userId, content, wantParent) {
    if (userId == null) return null;
    var normalized = String(content || '').trim();
    for (var k in commentStore) {
      var list = commentStore[k].filter(function (x) {
        return x.user_id === userId && (wantParent ? !!x.parent_id : !x.parent_id);
      });
      var exact = list.filter(function (x) { return String(x.content || '').trim() === normalized; })[0];
      if (exact) return exact;
      // 内容未命中时按 DOM 出现顺序取第一条未使用的（下方 enhance 会消费）
      if (list.length) return list[0];
    }
    return null;
  }

  function enhance() {
    injectCSS();
    if (!uid() && !isAdmin()) return;
    var items = document.querySelectorAll('.comment-item');
    var used = {};   // 防止同用户同内容的多条评论重复取同一条
    items.forEach(function (it) {
      var userEl = it.querySelector('.comment-user');
      var cm = userEl && String(userEl.textContent || '').match(/用户(\d+)/);
      var userId = cm ? parseInt(cm[1], 10) : null;
      var contentEl = it.querySelector('.comment-content');
      var content = contentEl ? contentEl.textContent : '';

      if (!it.querySelector('.comment-delete-btn')) {
        var meta = matchMeta(userId, content, false);
        if (meta && !used[meta.id] && canDelete(meta.user_id)) {
          used[meta.id] = true;
          var actions = it.querySelector('.comment-actions');
          if (actions) actions.appendChild(makeDeleteBtn(meta.id, 'comment-delete-btn'));
        }
      }
      // 回复项
      var replies = it.querySelectorAll('.reply-item');
      replies.forEach(function (r) {
        if (r.querySelector('.reply-delete-btn')) return;
        var ru = String(r.textContent || '').match(/用户(\d+)/);
        var ruid = ru ? parseInt(ru[1], 10) : null;
        var rcontent = r.querySelector('.reply-content') ? r.querySelector('.reply-content').textContent : '';
        var rmeta = matchMeta(ruid, rcontent, true);
        if (rmeta && !used[rmeta.id] && canDelete(rmeta.user_id)) {
          used[rmeta.id] = true;
          r.appendChild(makeDeleteBtn(rmeta.id, 'reply-delete-btn'));
        }
      });
    });
  }

  /* ---------- 启动：劫持 __LPDB__ 挂载瞬间 ---------- */
  function onReady(p) { patchRoute(); injectCSS(); }
  var val = window.__LPDB__;
  if (val && val.route) {
    onReady(val);
  } else {
    try {
      Object.defineProperty(window, '__LPDB__', {
        configurable: true, enumerable: true,
        get: function () { return val; },
        set: function (v) { val = v; if (v && v.route) onReady(v); }
      });
    } catch (e) {
      var t = 0;
      var boot = setInterval(function () {
        t++;
        if (LP() && LP().route) { clearInterval(boot); onReady(LP()); }
        else if (t > 400) clearInterval(boot);
      }, 20);
    }
  }
  setInterval(enhance, 500);
  document.addEventListener('DOMContentLoaded', injectCSS);
})();
