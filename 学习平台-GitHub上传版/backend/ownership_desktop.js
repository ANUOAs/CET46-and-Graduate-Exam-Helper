/* ============================================================
 * 用户自有内容删除增强 · 单机版（ownership_desktop.js）
 * 适用：双击打开 HTML（file: + 本地 LPDB）
 *
 * 覆盖：
 *   1. 学习社区：删除自己提的问题（管理员可删任意），级联删除回答
 *   2. 学习计划：删除计划时校验作者/管理员
 *   3. 课程关注：正确显示“已关注 · 取消关注”，点击即可取消
 * ============================================================ */
(function () {
  if (window.__OWNERSHIP_DESKTOP__) return;
  window.__OWNERSHIP_DESKTOP__ = true;

  var STYLE_ID = 'ownership-desktop-css';
  var questionStore = [];
  var favoriteIds = {};
  var favProbeKey = '';

  function LP() { return window.__LPDB__; }
  function db() { var p = LP(); return p && p.db ? p.db() : null; }
  function ok(data, message) {
    return { code: 0, message: message || 'success', data: data === undefined ? null : data };
  }
  function err(message) { return { code: 1, message: message, data: null }; }
  function curUser() {
    try { return JSON.parse(localStorage.getItem('lp_user') || 'null') || {}; } catch (e) { return {}; }
  }
  function uid() { return Number(curUser().id || 0); }
  function isAdmin() { return curUser().role === 'admin'; }
  function can(userId) {
    if (isAdmin()) return true;
    return userId != null && uid() && Number(userId) === uid();
  }

  function cacheQuestions() {
    var d = db();
    questionStore = d && d.questions ? d.questions.map(function (q) {
      return {
        id: q.id,
        user_id: q.user_id,
        title: String(q.title || '').trim(),
        content: String(q.content || '').trim()
      };
    }) : [];
  }
  function cacheFavorites() {
    var d = db();
    var u = curUser();
    favoriteIds = {};
    if (!d || !d.favorites || !u.id) return;
    d.favorites.forEach(function (f) {
      if (String(f.user_id) === String(u.id)) favoriteIds[f.course_id] = true;
    });
  }

  /* ---------- patch LPDB.route ---------- */
  function patchRoute() {
    var p = LP();
    if (!p || !p.route || p.__ownershipPatched) return;
    var orig = p.route;

    p.route = function (path, method, params, body) {
      var m = String(path || '');
      method = method || 'GET';

      // 删除问题：提问者/管理员，级联删除回答
      var qm = m.match(/^\/community\/questions\/(\d+)$/);
      if (qm && method === 'DELETE') {
        var d = db();
        if (!d || !d.questions) return err('本地数据库不可用');
        var id = parseInt(qm[1], 10);
        var q = d.questions.filter(function (x) { return x.id === id; })[0];
        if (!q) return err('问题不存在');
        if (!can(q.user_id)) return err('只有提问者或管理员可以删除');
        d.answers = (d.answers || []).filter(function (a) { return a.question_id !== id; });
        d.questions = d.questions.filter(function (x) { return x.id !== id; });
        if (p.save) p.save();
        cacheQuestions();
        return ok({ deleted: id }, '问题已删除');
      }

      // 删除计划：原 LPDB 无权限校验，这里补上
      var pm = m.match(/^\/plans\/(\d+)$/);
      if (pm && method === 'DELETE') {
        var d2 = db();
        var plan = d2 && d2.plans
          ? d2.plans.filter(function (x) { return x.id === parseInt(pm[1], 10); })[0]
          : null;
        if (plan && !can(plan.user_id)) return err('只能删除自己的学习计划');
        return orig.apply(this, arguments);
      }

      // 问答列表/详情：缓存元数据，供 DOM 加删除按钮
      if ((m === '/community/questions' || /^\/community\/questions\/\d+$/.test(m)) && method === 'GET') {
        var res = orig.apply(this, arguments);
        cacheQuestions();
        setTimeout(enhanceQuestions, 60);
        return res;
      }

      // 关注列表 / 切换关注：缓存关注状态，刷新按钮文案
      if (m === '/courses/favorites/me' && method === 'GET') {
        var res2 = orig.apply(this, arguments);
        cacheFavorites();
        setTimeout(updateFollowButton, 60);
        return res2;
      }
      var fm = m.match(/^\/courses\/(\d+)\/favorite$/);
      if (fm && method === 'POST') {
        var res3 = orig.apply(this, arguments);
        cacheFavorites();
        setTimeout(updateFollowButton, 60);
        return res3;
      }

      return orig.apply(this, arguments);
    };
    p.__ownershipPatched = true;
  }

  function injectCSS() {
    if (document.getElementById(STYLE_ID)) return;
    var st = document.createElement('style');
    st.id = STYLE_ID;
    st.textContent =
      '.question-delete-btn{margin-left:8px;}' +
      '.drawer-question-delete{margin-left:auto;}' +
      '.side-btn.follow-btn{font-weight:600;}' +
      '.lp-register-rules{font-size:12px;line-height:1.6;color:#606266;background:#f4f4f5;' +
      'border-radius:6px;padding:8px 10px;margin-bottom:12px;}';
    (document.head || document.documentElement).appendChild(st);
  }

  function makeDeleteButton(text, cls) {
    var b = document.createElement('button');
    b.className = 'el-button el-button--danger el-button--small is-plain ' + cls;
    b.type = 'button';
    b.textContent = text;
    return b;
  }

  function matchQuestion(userId, title, content) {
    if (userId == null) return null;
    var list = questionStore.filter(function (q) { return q.user_id === userId; });
    var exact = list.filter(function (q) {
      return q.title === title || q.content === content;
    })[0];
    return exact || list[0] || null;
  }

  function enhanceQuestions() {
    injectCSS();
    if (!location.hash || location.hash.indexOf('#/community') !== 0) return;
    var cards = document.querySelectorAll('.question-card');
    cards.forEach(function (card) {
      if (card.querySelector('.question-delete-btn')) return;
      var metaEl = card.querySelector('.q-meta');
      var um = metaEl && String(metaEl.textContent).match(/用户\s*#(\d+)/);
      var userId = um ? parseInt(um[1], 10) : null;
      var titleEl = card.querySelector('.q-title');
      var contentEl = card.querySelector('.q-content');
      var q = matchQuestion(
        userId,
        titleEl ? String(titleEl.textContent).trim() : '',
        contentEl ? String(contentEl.textContent).trim() : ''
      );
      if (!q || !can(q.user_id)) return;
      var btn = makeDeleteButton('删除', 'question-delete-btn');
      btn.onclick = function (e) {
        e.stopPropagation();
        if (!window.confirm('确定删除这个问题吗？其下所有回答也会一并删除，且不可恢复。')) return;
        var p = LP();
        var res = p && p.route ? p.route('/community/questions/' + q.id, 'DELETE') : err('本地库不可用');
        if (res && res.code === 0) {
          if (window.location.reload) window.location.reload();
        } else {
          window.alert((res && res.message) || '删除失败');
        }
      };
      var actions = card.querySelector('.q-actions') || card.querySelector('.q-bottom');
      if (actions) actions.appendChild(btn);
    });
  }

  function courseIdFromHash() {
    var m = String(location.hash || '').match(/#\/course\/(\d+)/);
    return m ? parseInt(m[1], 10) : null;
  }

  function updateFollowButton() {
    var cid = courseIdFromHash();
    if (!cid) return;
    var buttons = document.querySelectorAll('.side-btns .el-button');
    var btn = buttons[1];
    if (!btn) return;
    btn.classList.add('follow-btn');
    var text = favoriteIds[cid] ? '已关注 · 取消关注' : '关注课程';
    if (String(btn.textContent).trim() !== text) btn.textContent = text;
  }

  // 原课程详情页不会主动拉取关注列表，这里探测一次/每门课
  function probeFavorites() {
    var cid = courseIdFromHash();
    if (!cid || !localStorage.getItem('lp_user')) return;
    if (favProbeKey === String(cid)) return;
    var p = LP();
    if (!p || !p.route) return;
    favProbeKey = String(cid);
    p.route('/courses/favorites/me', 'GET');
  }

  // 单机版是旧 bundle，注册弹窗仍写着“至少3位/至少6位”，这里补上真实注册条件
  function enhanceRegisterDialog() {
    injectCSS();
    var dialogs = document.querySelectorAll('.el-dialog');
    dialogs.forEach(function (d) {
      var titleEl = d.querySelector('.el-dialog__title');
      if (!titleEl || String(titleEl.textContent).trim() !== '注册') return;
      var body = d.querySelector('.el-dialog__body');
      if (!body) return;
      if (!body.querySelector('.lp-register-rules')) {
        var note = document.createElement('div');
        note.className = 'lp-register-rules';
        note.textContent = '注册条件：用户名 2–50 位，密码 5–72 位；邮箱选填且不能重复；默认身份为学生。';
        body.insertBefore(note, body.firstChild);
      }
      var inputs = body.querySelectorAll('input');
      inputs.forEach(function (input) {
        var ph = String(input.getAttribute('placeholder') || '');
        if (ph.indexOf('至少3位') >= 0) {
          input.setAttribute('placeholder', '用户名：至少 2 位（字母/数字/汉字）');
        } else if (ph.indexOf('至少6位') >= 0) {
          input.setAttribute('placeholder', '密码：至少 5 位');
        }
      });
    });
  }

  function onReady(p) {
    patchRoute();
    injectCSS();
    cacheQuestions();
    cacheFavorites();
  }

  var t = 0;
  var boot = setInterval(function () {
    t++;
    if (LP() && LP().route) { clearInterval(boot); onReady(LP()); }
    else if (t > 400) clearInterval(boot);
  }, 20);
  setInterval(enhanceQuestions, 500);
  setInterval(updateFollowButton, 500);
  setInterval(enhanceRegisterDialog, 500);
  setInterval(probeFavorites, 1000);
  document.addEventListener('DOMContentLoaded', injectCSS);
})();
