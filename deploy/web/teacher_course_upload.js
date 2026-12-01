/* ===========================================================================
 * 教师 / 管理员 · 上传课程（首页 & 课程列表页注入）
 * ---------------------------------------------------------------------------
 * 背景：后端 POST /api/v1/courses 已支持教师/管理员建课，但前端没有入口。
 * 做法：不改 Vue 构建产物，运行时向首页「热门课程」标题栏、课程列表页插入按钮，
 *       点击弹出建课表单，直接调用 /api/v1/courses。
 * 权限：仅 role = teacher / admin 可见；学生看不到按钮。
 * 建课成功后跳到该课程详情页，可继续用「上传课程资料」添加讲义。
 * =========================================================================== */
(function () {
  'use strict';
  if (window.__TC_UPLOAD__) return;
  window.__TC_UPLOAD__ = true;

  var API = '/api/v1';

  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }
  function user() {
    try { return JSON.parse(localStorage.getItem('lp_user') || 'null') || {}; } catch (e) { return {}; }
  }
  function token() { return localStorage.getItem('lp_token') || ''; }
  function canManage() { var r = user().role; return r === 'teacher' || r === 'admin'; }
  function hash() { return location.hash || '#/'; }
  function onHome() { var h = hash(); return h === '' || h === '#/' || h === '#/home' || h.indexOf('#/?') === 0; }
  function onCourses() { return /^#\/courses(\?|$|\/)/.test(hash()); }

  /* ------------------------------------------------------------------ 样式 */
  function ensureStyle() {
    if ($('tc-style')) return;
    var st = document.createElement('style');
    st.id = 'tc-style';
    st.textContent = [
      '.tc-btn{display:inline-flex;align-items:center;gap:6px;border:1px solid #2563eb;background:#2563eb;color:#fff;',
      'border-radius:9px;padding:8px 16px;font-size:13.5px;font-weight:600;cursor:pointer;font-family:inherit;',
      'transition:all .15s;white-space:nowrap;}',
      '.tc-btn:hover{background:#1d4ed8;}',
      '.tc-btn.ghost{background:#f8fafc;color:#475569;border-color:#d1d5db;}',
      '.tc-btn.ghost:hover{background:#eef2f7;}',
      '.tc-fab{position:fixed;right:26px;bottom:88px;z-index:99990;box-shadow:0 8px 22px rgba(37,99,235,.32);',
      'border-radius:999px;padding:12px 20px;font-size:14px;}',
      '.tc-mask{position:fixed;inset:0;z-index:100010;background:rgba(15,23,42,.48);display:flex;',
      'align-items:flex-start;justify-content:center;overflow:auto;padding:24px 16px;}',
      '.tc-card{width:min(720px,100%);background:#fff;border-radius:16px;box-shadow:0 24px 60px rgba(15,23,42,.24);',
      'overflow:hidden;margin:auto;}',
      '.tc-top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;',
      'padding:20px 26px 14px;border-bottom:1px solid #eef2f7;}',
      '.tc-top h2{margin:0;font-size:19px;color:#0f172a;}',
      '.tc-top p{margin:6px 0 0;font-size:12.5px;color:#8a94a6;line-height:1.6;}',
      '.tc-x{border:0;background:#f3f4f6;color:#6b7280;width:30px;height:30px;border-radius:50%;',
      'font-size:17px;line-height:1;cursor:pointer;flex:none;}',
      '.tc-x:hover{background:#e5e7eb;color:#111827;}',
      '.tc-body{padding:18px 26px 8px;}',
      '.tc-row{display:grid;grid-template-columns:1fr 1fr;gap:14px;}',
      '@media(max-width:620px){.tc-row{grid-template-columns:1fr;}}',
      '.tc-field{margin-bottom:14px;}',
      '.tc-field label{display:block;font-size:12.5px;font-weight:600;color:#475569;margin-bottom:6px;}',
      '.tc-field label i{font-style:normal;color:#dc2626;margin-left:3px;}',
      '.tc-field input,.tc-field select,.tc-field textarea{width:100%;box-sizing:border-box;border:1px solid #d8dee9;',
      'border-radius:9px;padding:9px 11px;font-size:13.5px;color:#1f2937;background:#fff;font-family:inherit;outline:none;}',
      '.tc-field input:focus,.tc-field select:focus,.tc-field textarea:focus{border-color:#3b82f6;',
      'box-shadow:0 0 0 3px rgba(59,130,246,.14);}',
      '.tc-field textarea{min-height:82px;resize:vertical;line-height:1.7;}',
      '.tc-hintline{font-size:11.5px;color:#94a3b8;margin-top:5px;line-height:1.6;}',
      '.tc-cover{display:flex;gap:10px;align-items:center;}',
      '.tc-cover input{flex:1;}',
      '.tc-prev{width:72px;height:48px;border-radius:8px;border:1px solid #e5e7eb;object-fit:cover;',
      'background:#f8fafc;flex:none;display:none;}',
      '.tc-foot{display:flex;justify-content:flex-end;gap:10px;padding:14px 26px 22px;border-top:1px solid #eef2f7;',
      'margin-top:6px;}',
      '.tc-msg{margin:0 26px 4px;font-size:12.5px;color:#b91c1c;min-height:16px;line-height:1.6;}',
      '.tc-toast{position:fixed;left:50%;transform:translateX(-50%);top:24px;z-index:100100;background:#0f172a;',
      'color:#fff;padding:11px 20px;border-radius:10px;font-size:13.5px;box-shadow:0 10px 26px rgba(15,23,42,.28);',
      'opacity:0;transition:opacity .2s;max-width:82vw;line-height:1.6;}',
      '.tc-toast.show{opacity:1;}',
      '.tc-toast.err{background:#b91c1c;}',
      '.tc-toast.ok{background:#15803d;}'
    ].join('');
    document.head.appendChild(st);
  }

  /* ------------------------------------------------------------------ 提示 */
  var toastTimer = null;
  function toast(msg, kind) {
    ensureStyle();
    var t = $('tc-toast');
    if (!t) {
      t = document.createElement('div');
      t.id = 'tc-toast';
      document.body.appendChild(t);
    }
    t.className = 'tc-toast' + (kind ? ' ' + kind : '');
    t.textContent = msg;
    void t.offsetWidth;
    t.className = 'tc-toast show' + (kind ? ' ' + kind : '');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.className = 'tc-toast' + (kind ? ' ' + kind : ''); }, 3200);
  }

  /* ------------------------------------------------------------------ 请求 */
  function api(method, path, body) {
    var h = { 'Content-Type': 'application/json' };
    var tk = token();
    if (tk) h['Authorization'] = 'Bearer ' + tk;
    return fetch(API + path, { method: method, headers: h, body: body ? JSON.stringify(body) : undefined })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (d) {
          return { status: r.status, body: d };
        });
      });
  }

  function uploadCover(file) {
    var fd = new FormData();
    fd.append('file', file);
    fd.append('subdir', 'covers');
    var h = {};
    var tk = token();
    if (tk) h['Authorization'] = 'Bearer ' + tk;
    return fetch(API + '/upload', { method: 'POST', headers: h, body: fd }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (d) {
        return { status: r.status, body: d };
      });
    });
  }

  /* ------------------------------------------------------------------ 按钮 */
  function makeBtn(id, text, fab) {
    var b = document.createElement('button');
    b.id = id;
    b.type = 'button';
    b.className = 'tc-btn' + (fab ? ' tc-fab' : '');
    b.textContent = text;
    b.onclick = function (e) { e.preventDefault(); e.stopPropagation(); openModal(); };
    return b;
  }

  function cleanup() {
    ['tc-home-btn', 'tc-list-btn', 'tc-fab'].forEach(function (id) {
      var el = $(id); if (el) el.remove();
    });
  }

  function place() {
    ensureStyle();
    if (!canManage() || !(onHome() || onCourses())) { cleanup(); return; }

    if (onHome()) {
      if ($('tc-home-btn')) { var f = $('tc-fab'); if (f) f.remove(); return; }
      var heads = document.querySelectorAll('.section-head');
      var target = null;
      for (var i = 0; i < heads.length; i++) {
        if ((heads[i].textContent || '').indexOf('热门课程') >= 0) { target = heads[i]; break; }
      }
      if (target) {
        var b = makeBtn('tc-home-btn', '＋ 上传课程', false);
        b.style.marginLeft = '12px';
        b.style.marginRight = 'auto';
        var h2 = target.querySelector('h2');
        if (h2 && h2.nextSibling) target.insertBefore(b, h2.nextSibling);
        else target.appendChild(b);
        var fb = $('tc-fab'); if (fb) fb.remove();
        return;
      }
    }

    if (onCourses()) {
      if ($('tc-list-btn')) { var f2 = $('tc-fab'); if (f2) f2.remove(); return; }
      var tb = document.querySelector('.course-list .toolbar') || document.querySelector('.toolbar');
      if (tb) {
        var b2 = makeBtn('tc-list-btn', '＋ 上传课程', false);
        b2.style.marginLeft = 'auto';
        b2.style.flex = 'none';
        tb.appendChild(b2);
        var fb2 = $('tc-fab'); if (fb2) fb2.remove();
        return;
      }
    }

    // 兜底：找不到锚点时用右下角悬浮按钮
    if (!$('tc-fab')) document.body.appendChild(makeBtn('tc-fab', '＋ 上传课程', true));
    var hb = $('tc-home-btn'); if (hb) hb.remove();
    var lb = $('tc-list-btn'); if (lb) lb.remove();
  }

  /* ------------------------------------------------------------------ 弹窗 */
  var coverUrl = '';
  var submitting = false;

  function closeModal() {
    var m = $('tc-modal'); if (m) m.remove();
    document.body.style.overflow = '';
  }

  function openModal() {
    ensureStyle();
    if ($('tc-modal')) return;
    var u = user();

    var mask = document.createElement('div');
    mask.id = 'tc-modal';
    mask.className = 'tc-mask';
    mask.innerHTML =
      '<div class="tc-card" role="dialog" aria-modal="true">' +
        '<div class="tc-top"><div>' +
          '<h2>上传课程</h2>' +
          '<p>填写课程信息后创建；创建完成会跳到课程详情页，可继续上传讲义与视频。</p>' +
        '</div><button class="tc-x" id="tc-x" title="关闭">×</button></div>' +
        '<div class="tc-body">' +
          '<div class="tc-field"><label>课程名称<i>*</i></label>' +
            '<input id="tc-title" maxlength="150" placeholder="例：四级听力精讲 · 新闻篇"></div>' +
          '<div class="tc-row">' +
            '<div class="tc-field"><label>授课老师</label>' +
              '<input id="tc-teacher" maxlength="50" value="' + esc(u.real_name || u.username || '') + '"></div>' +
            '<div class="tc-field"><label>所属分类</label>' +
              '<select id="tc-cat"><option value="">不指定</option></select></div>' +
          '</div>' +
          '<div class="tc-row">' +
            '<div class="tc-field"><label>收费类型</label>' +
              '<select id="tc-free"><option value="free">免费</option><option value="paid">付费</option></select></div>' +
            '<div class="tc-field"><label>上架状态</label>' +
              '<select id="tc-status"><option value="online">立即上架</option><option value="offline">暂不上架</option></select></div>' +
          '</div>' +
          '<div class="tc-field"><label>封面图片</label>' +
            '<div class="tc-cover">' +
              '<input id="tc-cover" placeholder="可不填；也可点右侧按钮上传一张图片">' +
              '<img id="tc-prev" class="tc-prev" alt="封面预览">' +
              '<button type="button" class="tc-btn ghost" id="tc-cover-btn">选择图片</button>' +
              '<input type="file" id="tc-cover-file" accept="image/*" style="display:none">' +
            '</div>' +
            '<div class="tc-hintline">支持 jpg / png / webp，建议 16:9，单张不超过 5MB。</div></div>' +
          '<div class="tc-field"><label>课程简介</label>' +
            '<textarea id="tc-desc" maxlength="500" placeholder="这门课讲什么、适合谁学"></textarea></div>' +
          '<div class="tc-field"><label>课程大纲</label>' +
            '<textarea id="tc-outline" style="min-height:70px" placeholder="第一章 …&#10;第二章 …"></textarea></div>' +
        '</div>' +
        '<div class="tc-msg" id="tc-msg"></div>' +
        '<div class="tc-foot">' +
          '<button type="button" class="tc-btn ghost" id="tc-cancel">取消</button>' +
          '<button type="button" class="tc-btn" id="tc-submit">确认上传</button>' +
        '</div>' +
      '</div>';
    document.body.appendChild(mask);
    document.body.style.overflow = 'hidden';

    $('tc-x').onclick = closeModal;
    $('tc-cancel').onclick = closeModal;
    mask.addEventListener('click', function (e) { if (e.target === mask) closeModal(); });
    document.addEventListener('keydown', function escKey(e) {
      if (e.key === 'Escape') { closeModal(); document.removeEventListener('keydown', escKey); }
    });

    // 分类
    api('GET', '/courses/categories').then(function (r) {
      var list = (r.body && r.body.data) || [];
      var sel = $('tc-cat'); if (!sel) return;
      list.forEach(function (c) {
        var o = document.createElement('option');
        o.value = c.id; o.textContent = c.name;
        sel.appendChild(o);
      });
    }).catch(function () { });

    // 封面
    var prev = $('tc-prev');
    $('tc-cover').addEventListener('input', function () {
      coverUrl = this.value.trim();
      if (coverUrl) { prev.src = coverUrl; prev.style.display = 'block'; }
      else { prev.style.display = 'none'; }
    });
    $('tc-cover-btn').onclick = function () { $('tc-cover-file').click(); };
    $('tc-cover-file').onchange = function () {
      var f = this.files && this.files[0];
      if (!f) return;
      if (f.size > 5 * 1024 * 1024) { toast('图片不要超过 5MB', 'err'); return; }
      var btn = $('tc-cover-btn');
      btn.disabled = true; btn.textContent = '上传中…';
      uploadCover(f).then(function (r) {
        btn.disabled = false; btn.textContent = '选择图片';
        if (r.status === 200 && r.body && r.body.data && r.body.data.url) {
          coverUrl = r.body.data.url;
          $('tc-cover').value = coverUrl;
          prev.src = coverUrl; prev.style.display = 'block';
          toast('封面已上传', 'ok');
        } else {
          toast('封面上传失败：' + ((r.body && r.body.message) || r.status), 'err');
        }
      }).catch(function () {
        btn.disabled = false; btn.textContent = '选择图片';
        toast('封面上传失败：连不上服务（请先启动一键启动脚本）', 'err');
      });
    };

    $('tc-submit').onclick = submit;
    setTimeout(function () { var t = $('tc-title'); if (t) t.focus(); }, 60);
  }

  function fail(msg) { var m = $('tc-msg'); if (m) m.textContent = msg || ''; }

  function submit() {
    if (submitting) return;
    var title = ($('tc-title').value || '').trim();
    if (!title) { fail('请填写课程名称'); $('tc-title').focus(); return; }
    fail('');

    var payload = {
      title: title,
      teacher_name: ($('tc-teacher').value || '').trim() || null,
      category_id: $('tc-cat').value ? Number($('tc-cat').value) : null,
      cover: coverUrl || ($('tc-cover').value || '').trim() || null,
      description: ($('tc-desc').value || '').trim() || null,
      outline: ($('tc-outline').value || '').trim() || null,
      free_type: $('tc-free').value,
      status: $('tc-status').value
    };

    var btn = $('tc-submit');
    submitting = true;
    btn.disabled = true; btn.textContent = '上传中…';

    api('POST', '/courses', payload).then(function (r) {
      submitting = false;
      btn.disabled = false; btn.textContent = '确认上传';
      if (r.status === 200 || r.status === 201) {
        var id = r.body && r.body.data && r.body.data.id;
        closeModal();
        toast('课程已创建，正在打开课程详情…', 'ok');
        setTimeout(function () {
          location.hash = id ? ('#/course/' + id) : '#/courses';
        }, 600);
        return;
      }
      if (r.status === 401) { fail('登录已过期，请重新登录后再试'); return; }
      if (r.status === 403) { fail('当前账号没有建课权限（需教师或管理员）'); return; }
      fail('创建失败：' + ((r.body && (r.body.message || r.body.detail)) || ('HTTP ' + r.status)));
    }).catch(function () {
      submitting = false;
      btn.disabled = false; btn.textContent = '确认上传';
      fail('创建失败：连不上服务。请确认「一键启动」的两个黑窗口还开着。');
    });
  }

  /* ------------------------------------------------------------------ 循环 */
  var autoOpened = false;
  function maybeAutoOpen() {
    if (autoOpened) return;
    if (!canManage()) return;
    if (location.hash.indexOf('tcopen=1') < 0) return;
    autoOpened = true;          // 支持 /#/?tcopen=1 直接弹出建课表单（可放进收藏夹）
    setTimeout(openModal, 120);
  }

  function tick() {
    try { place(); maybeAutoOpen(); } catch (e) { }
  }
  window.addEventListener('hashchange', function () { setTimeout(tick, 260); });
  window.addEventListener('popstate', function () { setTimeout(tick, 260); });
  window.addEventListener('storage', function (e) {
    if (e.key === 'lp_user' || e.key === 'lp_token') setTimeout(tick, 120);
  });
  setTimeout(tick, 900);
  setInterval(tick, 700);
})();
