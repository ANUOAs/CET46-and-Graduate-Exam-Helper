/* ===========================================================================
 * 学研课堂 · 作业自动批改 + 学习报告（注入到桌面双击版与 8000 平台版）
 * ---------------------------------------------------------------------------
 * 对齐实验指导书 AI 模块四项进阶必做：
 *   - 智能答疑 / 学习路径推荐：由 ai_answer_ui.js + ai_plan_wizard.js 提供
 *   - 作业自动批改（本脚本）：挂在「AI 助手」页，拆成「智能答疑 / 作业批改」两个标签
 *   - 学习报告生成（本脚本）：挂在「学习计划」页，弹窗内先展示历史报告 + 立即生成入口，
 *     生成后询问是否保存；每条报告独立留存，可查看 / 删除，不会被新报告覆盖
 *
 * 数据来源：全部走本地 AI 服务 127.0.0.1:8020，真实 SQLite 聚合 + DeepSeek；
 *           不改动原 Vue 业务代码，只追加 DOM，重复注入幂等。
 * =========================================================================== */
(function () {
  'use strict';
  var BASE = window.__AI_BASE__ || (location.protocol === 'file:'
    ? 'http://127.0.0.1:8020' : location.origin);
  var TOKEN = 'demo-token';

  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }
  function uid() {
    try {
      var u = JSON.parse(localStorage.getItem('lp_user') || 'null') || {};
      return ({ admin: 1, teacher: 2, student: 3 })[u.username] || parseInt(u.id, 10) || 3;
    } catch (e) { return 3; }
  }
  function route() { return location.hash || ''; }
  function onAi() { return /^#\/ai(?:[/?#]|$)/.test(route()); }
  function onPlan() { return /^#\/plan(?:[/?#]|$)/.test(route()); }
  function api(path, body, method) {
    var opt = {
      method: method || (body ? 'POST' : 'GET'),
      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + TOKEN }
    };
    if (body) opt.body = JSON.stringify(body);
    var sep = path.indexOf('?') >= 0 ? '&' : '?';
    return fetch(BASE + path + sep + 'user_id=' + uid(), opt)
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (j && j.code !== 0 && j.code !== undefined) throw new Error(j.message || '服务返回错误');
        return j;
      });
  }
  function toast(msg) {
    var t = $('aem-toast');
    if (!t) {
      t = document.createElement('div'); t.id = 'aem-toast'; t.className = 'aem-toast';
      document.body.appendChild(t);
    }
    t.textContent = msg; t.className = 'aem-toast show';
    clearTimeout(t._timer);
    t._timer = setTimeout(function () { t.className = 'aem-toast'; }, 3200);
  }

  // ------------------------------------------------------------------ 样式
  var CSS = [
    '.aem-tabs{display:inline-flex;gap:4px;background:#f1f5f9;border-radius:10px;padding:4px;margin:6px 0 18px;}',
    '.aem-tab{border:0;background:transparent;color:#64748b;border-radius:8px;padding:8px 18px;',
    'font-size:13.5px;font-weight:600;cursor:pointer;font-family:inherit;transition:all .16s;}',
    '.aem-tab.on{background:#fff;color:#1d4ed8;box-shadow:0 2px 8px rgba(15,23,42,.10);}',
    '.aem-panel{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:22px 24px;',
    'box-shadow:0 4px 18px rgba(15,23,42,.05);margin-bottom:20px;}',
    '.aem-panel h3{margin:0 0 6px;font-size:17px;color:#0f172a;}',
    '.aem-panel .aem-hint{margin:0 0 16px;font-size:12.5px;color:#94a3b8;line-height:1.7;}',
    '.aem-field{margin-bottom:14px;}',
    '.aem-field label{display:block;font-size:12.5px;color:#475569;font-weight:600;margin-bottom:6px;}',
    '.aem-field input,.aem-field select,.aem-field textarea{width:100%;box-sizing:border-box;',
    'border:1px solid #d1d5db;border-radius:8px;padding:9px 11px;font-size:13px;color:#0f172a;',
    'font-family:inherit;outline:none;background:#fff;}',
    '.aem-field textarea{min-height:150px;resize:vertical;line-height:1.7;',
    'font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace;font-size:12.5px;}',
    '.aem-field input:focus,.aem-field textarea:focus,.aem-field select:focus{border-color:#3b82f6;',
    'box-shadow:0 0 0 3px #dbeafe;}',
    '.aem-row{display:grid;grid-template-columns:1fr 180px;gap:14px;}',
    '@media(max-width:620px){.aem-row{grid-template-columns:1fr}}',
    '.aem-btn{border:1px solid #2563eb;background:#2563eb;color:#fff;border-radius:9px;',
    'padding:10px 20px;font-size:13.5px;font-weight:600;cursor:pointer;font-family:inherit;',
    'transition:all .16s;}',
    '.aem-btn:hover{background:#1d4ed8;} .aem-btn:disabled{opacity:.6;cursor:not-allowed;}',
    '.aem-btn.ghost{background:#f8fafc;color:#475569;border-color:#d1d5db;}',
    '.aem-score{display:flex;align-items:baseline;gap:10px;background:linear-gradient(135deg,#eff6ff,#f0f9ff);',
    'border:1px solid #bfdbfe;border-radius:12px;padding:16px 20px;margin-bottom:16px;}',
    '.aem-score b{font-size:34px;color:#1d4ed8;line-height:1;}',
    '.aem-score span{font-size:13px;color:#64748b;}',
    '.aem-sec-t{margin:16px 0 8px;font-size:14px;color:#1d4ed8;font-weight:700;}',
    '.aem-list{margin:0;padding-left:20px;}',
    '.aem-list li{font-size:13px;color:#374151;line-height:1.85;margin-bottom:5px;}',
    '.aem-dim{display:flex;justify-content:space-between;gap:12px;border:1px solid #e2e8f0;',
    'border-radius:8px;padding:9px 12px;margin-bottom:8px;font-size:13px;}',
    '.aem-dim b{color:#0f172a;} .aem-dim span{color:#475569;}',
    '.aem-tag{display:inline-block;background:#f1f5f9;border-radius:6px;padding:3px 9px;',
    'font-size:12px;color:#475569;margin:2px 5px 2px 0;}',
    '.aem-report-btn{display:inline-flex;align-items:center;gap:6px;margin-left:10px;',
    'border:1px solid #7c3aed;background:#f5f3ff;color:#6d28d9;border-radius:999px;',
    'padding:7px 14px;font-size:13px;font-weight:600;cursor:pointer;font-family:inherit;',
    'vertical-align:middle;transition:all .16s;}',
    '.aem-report-btn:hover{background:#7c3aed;color:#fff;transform:translateY(-1px);}',
    '.aem-mask{position:fixed;inset:0;z-index:100050;background:rgba(15,23,42,.46);',
    'display:flex;align-items:center;justify-content:center;padding:22px;',
    'font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",sans-serif;}',
    '.aem-card{width:min(720px,100%);max-height:min(88vh,860px);overflow:auto;background:#fff;',
    'border-radius:18px;box-shadow:0 24px 70px rgba(15,23,42,.28);color:#1f2937;}',
    '.aem-card-top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;',
    'padding:24px 28px 0;}',
    '.aem-card-top h2{margin:0;font-size:21px;color:#111827;}',
    '.aem-card-top p{margin:8px 0 0;font-size:13px;color:#6b7280;line-height:1.7;}',
    '.aem-x{border:0;background:#f3f4f6;color:#6b7280;width:30px;height:30px;border-radius:50%;',
    'font-size:18px;cursor:pointer;flex:none;}',
    '.aem-card-body{padding:18px 28px 26px;}',
    '.aem-metric{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:16px;}',
    '@media(max-width:620px){.aem-metric{grid-template-columns:1fr}}',
    '.aem-metric div{background:#f8fafc;border:1px solid #e5e7eb;border-radius:10px;padding:14px;text-align:center;}',
    '.aem-metric b{display:block;font-size:22px;color:#1d4ed8;line-height:1.2;}',
    '.aem-metric span{font-size:12px;color:#64748b;}',
    '.aem-note{background:#f0f9ff;border:1px solid #bae6fd;border-radius:10px;padding:11px 14px;',
    'font-size:12.5px;color:#475569;line-height:1.8;margin-top:16px;}',
    '.aem-loading{text-align:center;padding:34px 0;color:#64748b;font-size:14px;}',
    '.aem-toast{position:fixed;right:18px;bottom:20px;z-index:100060;background:#0f172a;color:#fff;',
    'border-radius:10px;padding:12px 18px;font-size:13px;line-height:1.6;',
    'box-shadow:0 10px 30px rgba(15,23,42,.3);opacity:0;transition:opacity .25s;pointer-events:none;}',
    '.aem-toast.show{opacity:1;}',
    /* 作业帮式上传入口 */
    '.aem-up-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:18px;}',
    '@media(max-width:680px){.aem-up-grid{grid-template-columns:repeat(2,1fr);}}',
    '.aem-up-card{border:1px solid #e2e8f0;border-radius:12px;background:#fff;padding:14px 6px;',
    'text-align:center;cursor:pointer;transition:all .16s;user-select:none;}',
    '.aem-up-card:hover{border-color:#93c5fd;background:#f8fbff;transform:translateY(-2px);}',
    '.aem-up-card.on{border-color:#2563eb;background:#eff6ff;box-shadow:0 0 0 2px #dbeafe;}',
    '.aem-up-card .ic{display:block;font-size:23px;line-height:1;margin-bottom:7px;}',
    '.aem-up-card .lb{display:block;font-size:12.5px;color:#334155;font-weight:600;}',
    '.aem-up-card .sub{display:block;font-size:10.5px;color:#94a3b8;margin-top:3px;}',
    '.aem-up-pane{display:none;} .aem-up-pane.on{display:block;}',
    '.aem-drop{border:2px dashed #cbd5e1;border-radius:12px;padding:26px 16px;text-align:center;',
    'background:#f8fafc;cursor:pointer;color:#64748b;font-size:13px;line-height:1.9;transition:all .16s;}',
    '.aem-drop:hover{border-color:#3b82f6;background:#eff6ff;color:#1d4ed8;}',
    '.aem-filelist{margin-top:10px;font-size:12.5px;color:#475569;}',
    '.aem-file-item{display:flex;align-items:center;gap:9px;border:1px solid #e2e8f0;border-radius:9px;',
    'background:#fff;padding:8px 10px;margin-bottom:6px;}',
    '.aem-file-item .fi{font-size:15px;flex:none;}',
    '.aem-file-item .fn{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#334155;}',
    '.aem-file-item .fs{color:#94a3b8;font-size:11px;flex:none;}',
    '.aem-file-del{border:none;background:#f1f5f9;color:#64748b;border-radius:6px;',
    'width:24px;height:24px;line-height:1;cursor:pointer;font-size:13px;flex:none;font-family:inherit;}',
    '.aem-file-del:hover{background:#fee2e2;color:#b91c1c;}',
    '.aem-clear{border:1px solid #e2e8f0;background:#f8fafc;color:#64748b;border-radius:7px;',
    'padding:5px 12px;font-size:12px;cursor:pointer;font-family:inherit;margin-top:2px;}',
    '.aem-clear:hover{background:#fee2e2;color:#b91c1c;border-color:#fecaca;}',
    '.aem-framework-note{background:#fffbeb;border:1px solid #fde68a;border-radius:10px;',
    'padding:11px 14px;font-size:12.5px;color:#92400e;line-height:1.8;margin-top:12px;}',
    /* 学习报告：立即生成入口 + 历史报告管理 */
    '.aem-report-entry{background:linear-gradient(135deg,#f5f3ff,#eff6ff);border:1px solid #ddd6fe;',
    'border-radius:14px;padding:18px 20px;margin-bottom:18px;}',
    '.aem-report-entry h3{margin:0 0 6px;font-size:16px;color:#5b21b6;}',
    '.aem-report-entry .aem-hint{margin:0 0 12px;font-size:12.5px;color:#6b7280;line-height:1.8;}',
    '.aem-gen-result{margin-top:12px;}',
    '.aem-history{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:18px 20px;}',
    '.aem-history h3{margin:0 0 4px;font-size:15.5px;color:#0f172a;}',
    '.aem-history .aem-hint{margin:0 0 12px;font-size:12px;color:#94a3b8;line-height:1.7;}',
    '.aem-report-item{display:flex;align-items:center;gap:10px;border:1px solid #eef2f7;border-radius:10px;',
    'padding:10px 12px;margin-bottom:8px;}',
    '.aem-report-item .nm{flex:1;font-size:13px;color:#334155;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}',
    '.aem-report-item .nm i{font-style:normal;color:#94a3b8;font-size:11.5px;margin-left:6px;}',
    '.aem-mini{border:1px solid #d1d5db;background:#f8fafc;color:#475569;border-radius:7px;',
    'padding:5px 11px;font-size:12px;cursor:pointer;font-family:inherit;}',
    '.aem-mini:hover{background:#eef2f7;}',
    '.aem-mini.del{color:#b91c1c;border-color:#fecaca;background:#fef2f2;}',
    '.aem-mini.del:hover{background:#fee2e2;}',
    '.aem-mini.keep{color:#15803d;border-color:#bbf7d0;background:#f0fdf4;}',
    '.aem-mini.view{color:#6d28d9;border-color:#ddd6fe;background:#f5f3ff;}',
    '.aem-mini.view:hover{background:#ede9fe;}',
    '.aem-empty{font-size:12.5px;color:#94a3b8;padding:6px 0;}',
    '.aem-today-jump{display:inline-block;margin-left:8px;font-size:12px;color:#2563eb;',
    'border:1px solid #bfdbfe;background:#eff6ff;border-radius:7px;padding:3px 9px;',
    'cursor:pointer;white-space:nowrap;}',
    '.aem-today-jump:hover{background:#dbeafe;}',
    '.aem-today-item-title{cursor:pointer;}',
    '.aem-today-item-title:hover{color:#2563eb;}'
  ].join('');

  var built = false;
  function build() {
    if (built) return;
    built = true;
    var st = document.createElement('style');
    st.id = 'aem-style'; st.textContent = CSS;
    document.head.appendChild(st);
    var t = document.createElement('div');
    t.id = 'aem-toast'; t.className = 'aem-toast';
    document.body.appendChild(t);
  }

  // ================================================================== 作业批改
  var gradeView = false;   // false=智能答疑（原页面），true=作业批改

  function findH1(text) {
    var hs = document.querySelectorAll('h1, .title');
    for (var i = 0; i < hs.length; i++) {
      if ((hs[i].textContent || '').indexOf(text) >= 0) return hs[i];
    }
    return null;
  }
  function aiPageRoot(h1) {
    // h1 位于 .page-head，再往上一层是 .ai-page 容器
    var head = h1.closest ? h1.closest('.page-head') : null;
    return (head && head.parentNode) || h1.parentNode;
  }

  function ensureAiTabs() {
    if (!onAi()) return;
    var h1 = findH1('AI 学习助手');
    if (!h1) return;
    if ($('aem-tabs')) return;
    var root = aiPageRoot(h1);
    if (!root) return;

    var tabs = document.createElement('div');
    tabs.id = 'aem-tabs'; tabs.className = 'aem-tabs';
    tabs.innerHTML =
      '<button class="aem-tab on" id="aem-tab-chat">💬 智能答疑</button>' +
      '<button class="aem-tab" id="aem-tab-grade">📝 作业批改</button>';
    // 插到 .page-head 之后
    var head = h1.closest ? h1.closest('.page-head') : null;
    if (head && head.nextSibling) root.insertBefore(tabs, head.nextSibling);
    else root.appendChild(tabs);

    $('aem-tab-chat').onclick = function () { switchTab(false); };
    $('aem-tab-grade').onclick = function () { switchTab(true); };
  }

  function switchTab(grade) {
    gradeView = grade;
    var c = $('aem-tab-chat'), g = $('aem-tab-grade');
    if (c) c.className = 'aem-tab' + (grade ? '' : ' on');
    if (g) g.className = 'aem-tab' + (grade ? ' on' : '');
    var panel = $('aem-grade-panel');
    if (grade) {
      if (!panel) {
        panel = buildGradePanel();
        // 挂在标签所在页面容器内、紧贴标签下方，避免掉到 body 末尾导致空白
        var tabs = $('aem-tabs');
        var root = tabs && tabs.parentNode ? tabs.parentNode : document.body;
        root.insertBefore(panel, tabs ? tabs.nextSibling : null);
      }
      panel.style.display = 'block';
      hideOriginalChat(true);
    } else {
      if (panel) panel.style.display = 'none';
      hideOriginalChat(false);
    }
  }

  function hideOriginalChat(hide) {
    var root = (function () {
      var h1 = findH1('AI 学习助手');
      if (!h1) return null;
      var head = h1.closest ? h1.closest('.page-head') : null;
      return (head && head.parentNode) || null;
    })();
    if (!root) return;
    var nodes = root.querySelectorAll('.today-card, .chat-layout');
    for (var i = 0; i < nodes.length; i++) {
      nodes[i].style.display = hide ? 'none' : '';
    }
  }

  var UPLOAD_KINDS = [
    { id: 'photo', ic: '📷', lb: '拍照搜题', sub: '可多选 · 拍下题目' },
    { id: 'image', ic: '🖼️', lb: '上传图片', sub: '可多选 · JPG / PNG' },
    { id: 'file', ic: '📄', lb: '上传文档', sub: '可多选 · PDF / Word / TXT' },
    { id: 'text', ic: '✍️', lb: '粘贴题目', sub: '文字粘贴' },
    { id: 'code', ic: '💻', lb: '提交代码', sub: '编程题批改' }
  ];
  var uploadKind = 'code';

  function buildGradePanel() {
    var p = document.createElement('div');
    p.id = 'aem-grade-panel'; p.className = 'aem-panel';
    var cards = UPLOAD_KINDS.map(function (k) {
      return '<div class="aem-up-card' + (k.id === 'code' ? ' on' : '') + '" data-kind="' + k.id + '">' +
        '<span class="ic">' + k.ic + '</span><span class="lb">' + k.lb + '</span>' +
        '<span class="sub">' + k.sub + '</span></div>';
    }).join('');
    var fileAccept = {
      photo: 'image/*', image: 'image/*',
      file: '.pdf,.doc,.docx,.txt,.md'
    };
    var panes = UPLOAD_KINDS.map(function (k) {
      var inner = '';
      if (fileAccept[k.id]) {
        inner = '<div class="aem-drop" data-drop="' + k.id + '">' +
          '点击选择文件，或把文件拖到这里（可一次选多个）<br><span style="font-size:11.5px;color:#94a3b8">支持 ' +
          esc(fileAccept[k.id].replace(/,/g, ' / ')) + '</span></div>' +
          '<input type="file" id="aem-file-' + k.id + '" accept="' + esc(fileAccept[k.id]) + '" multiple style="display:none">' +
          '<div class="aem-filelist" id="aem-files-' + k.id + '"></div>';
      } else if (k.id === 'text') {
        inner = '<div class="aem-field"><label>题目内容</label>' +
          '<textarea id="aem-text" placeholder="把作业题目粘贴到这里…" style="min-height:120px;font-family:inherit"></textarea></div>';
      } else {
        inner = '<div class="aem-row">' +
          '<div class="aem-field"><label>题目 / 需求描述</label>' +
          '<input id="aem-problem" placeholder="例：编写函数判断一个整数是否为素数"></div>' +
          '<div class="aem-field"><label>编程语言</label><select id="aem-lang">' +
          '<option value="python">Python</option><option value="javascript">JavaScript</option>' +
          '<option value="java">Java</option><option value="cpp">C++</option>' +
          '<option value="c">C</option><option value="go">Go</option></select></div></div>' +
          '<div class="aem-field"><label>你的代码</label>' +
          '<textarea id="aem-code" placeholder="把代码粘贴到这里…"></textarea></div>';
      }
      return '<div class="aem-up-pane' + (k.id === 'code' ? ' on' : '') + '" data-pane="' + k.id + '">' + inner + '</div>';
    }).join('');

    p.innerHTML =
      '<h3>作业自动批改 · 作业帮式上传</h3>' +
      '<p class="aem-hint">选择一种方式提交作业。图片 / 文档 / 拍照的识别接口由前端与后端同学接入（' +
      '下方黄色提示为预留位）；「提交代码」已接通真实 AI 评分，可直接试用。</p>' +
      '<div class="aem-up-grid">' + cards + '</div>' +
      panes +
      '<div class="aem-framework-note" id="aem-fw-note" style="display:none"></div>' +
      '<button class="aem-btn" id="aem-grade-btn" style="margin-top:6px">提交批改</button>' +
      '<div id="aem-grade-result"></div>';

    var cs = p.querySelectorAll('.aem-up-card');
    for (var i = 0; i < cs.length; i++) {
      cs[i].onclick = (function (el) {
        return function () { switchUpload(el.getAttribute('data-kind')); };
      })(cs[i]);
    }
    bindDrop(p, 'photo'); bindDrop(p, 'image'); bindDrop(p, 'file');
    p.querySelector('#aem-grade-btn').onclick = submitGrade;
    return p;
  }

  // 每个入口独立保存已选文件（File 对象）：支持一次多选、分多次追加、逐个删除、清空
  var selectedFiles = { photo: [], image: [], file: [] };

  function fmtSize(n) {
    if (n < 1024) return n + ' B';
    if (n < 1024 * 1024) return (n / 1024).toFixed(1) + ' KB';
    return (n / 1024 / 1024).toFixed(1) + ' MB';
  }

  function bindDrop(root, kind) {
    var drop = root.querySelector('[data-drop="' + kind + '"]');
    var input = root.querySelector('#aem-file-' + kind);
    if (!drop || !input) return;
    drop.onclick = function () { input.click(); };
    drop.ondragover = function (e) { e.preventDefault(); this.style.borderColor = '#3b82f6'; };
    drop.ondragleave = function (e) { e.preventDefault(); this.style.borderColor = ''; };
    drop.ondrop = function (e) {
      e.preventDefault();
      this.style.borderColor = '';
      addFiles(e.dataTransfer.files, kind);
    };
    input.onchange = function () {
      addFiles(input.files, kind);
      input.value = '';   // 清空输入，允许再次选择同一个文件
    };
    renderFileList(kind);
  }

  function addFiles(fileList, kind) {
    var arr = selectedFiles[kind] || (selectedFiles[kind] = []);
    for (var i = 0; i < fileList.length; i++) {
      var f = fileList[i];
      var dup = false;
      for (var j = 0; j < arr.length; j++) {
        if (arr[j].name === f.name && arr[j].size === f.size &&
            arr[j].lastModified === f.lastModified) { dup = true; break; }
      }
      if (!dup) arr.push(f);
    }
    renderFileList(kind);
  }

  function removeFile(kind, index) {
    var arr = selectedFiles[kind] || [];
    if (index >= 0 && index < arr.length) arr.splice(index, 1);
    renderFileList(kind);
  }

  function renderFileList(kind) {
    var list = $('aem-files-' + kind);
    if (!list) return;
    var arr = selectedFiles[kind] || [];
    if (!arr.length) {
      list.innerHTML = '<div class="aem-empty">还没有选择文件，可一次选多个，也可以分多次添加</div>';
      return;
    }
    var html = '';
    for (var i = 0; i < arr.length; i++) {
      html += '<div class="aem-file-item">' +
        '<span class="fi">📄</span>' +
        '<span class="fn" title="' + esc(arr[i].name) + '">' + esc(arr[i].name) + '</span>' +
        '<span class="fs">' + fmtSize(arr[i].size) + '</span>' +
        '<button type="button" class="aem-file-del" data-i="' + i + '" title="移除这个文件">✕</button>' +
        '</div>';
    }
    html += '<button type="button" class="aem-clear">清空全部文件</button>';
    list.innerHTML = html;
    var dels = list.querySelectorAll('.aem-file-del');
    for (var k = 0; k < dels.length; k++) {
      dels[k].onclick = (function (idx) {
        return function () { removeFile(kind, idx); };
      })(parseInt(dels[k].getAttribute('data-i'), 10));
    }
    var clear = list.querySelector('.aem-clear');
    if (clear) clear.onclick = function () { selectedFiles[kind] = []; renderFileList(kind); };

    var note = $('aem-fw-note');
    if (note && arr.length) {
      note.style.display = 'block';
      note.textContent = '已选 ' + arr.length + ' 个文件，可继续添加或逐个删除。' +
        '注意：图片 / PDF / Word 的内容解析（OCR）接口尚未接入，提交后不会真的批改；' +
        '需要立即体验真实 AI 评分，请切到「💻 提交代码」。';
    }
  }

  function switchUpload(kind) {
    uploadKind = kind;
    var p = $('aem-grade-panel'); if (!p) return;
    var cs = p.querySelectorAll('.aem-up-card');
    for (var i = 0; i < cs.length; i++) {
      cs[i].className = 'aem-up-card' + (cs[i].getAttribute('data-kind') === kind ? ' on' : '');
    }
    var ps = p.querySelectorAll('.aem-up-pane');
    for (var j = 0; j < ps.length; j++) {
      ps[j].className = 'aem-up-pane' + (ps[j].getAttribute('data-pane') === kind ? ' on' : '');
    }
    var note = $('aem-fw-note');
    if (note) {
      if (kind === 'code' || kind === 'text') note.style.display = 'none';
      else {
        note.style.display = 'block';
        note.textContent = '预留位：此类作业需前端压缩/预览 + 后端 OCR / 文件解析（建议 POST /api/v1/homework/upload），' +
          '解析出题目后交给 AI 评分。当前仅搭好上传卡片框架，解析链路待前后端接入。';
      }
    }
    var box = $('aem-grade-result'); if (box) box.innerHTML = '';
  }

  function submitGrade() {
    var box = $('aem-grade-result');
    if (uploadKind === 'code') {
      var problem = ($('aem-problem') || {}).value || '';
      var code = ($('aem-code') || {}).value || '';
      var lang = ($('aem-lang') || {}).value || 'python';
      if (!code.trim()) { toast('请先粘贴要批改的代码'); return; }
      var btn = $('aem-grade-btn');
      btn.disabled = true; btn.textContent = '批改中…（约 10~30 秒）';
      box.innerHTML = '<div class="aem-loading">AI 正在按评分标准逐项批改…</div>';
      api('/ai/homework/grade', {
        problem_id: problem.trim() || '编程作业', language: lang, code: code,
        course_id: 1
      }).then(function (j) {
        btn.disabled = false; btn.textContent = '提交批改';
        renderGrade(j.data || {}, box);
      }).catch(function (e) {
        btn.disabled = false; btn.textContent = '提交批改';
        box.innerHTML = '<div class="aem-note" style="background:#fef2f2;border-color:#fecaca;color:#b91c1c">' +
          '批改失败：' + esc(e.message) + '。请确认 AI 服务已启动。</div>';
      });
      return;
    }
    // 非代码入口：框架占位，识别接口由前后端接入
    var ok = uploadKind === 'text'
      ? !!((($('aem-text') || {}).value || '').trim())
      : !!((selectedFiles[uploadKind] || []).length);
    if (!ok) { toast('请先选择文件或粘贴题目内容'); return; }
    box.innerHTML = '<div class="aem-framework-note">' +
      '已收到你提交的 ' + ((selectedFiles[uploadKind] || []).length) + ' 个' +
      ({ photo: '拍照题目', image: '图片', file: '文档', text: '文字题目' }[uploadKind] || '作业') +
      '。识别与评分链路预留给前后端：<br>' +
      '① 前端：图片压缩 / 文件预览 /上传到对象存储；<br>' +
      '② 后端：OCR / 文档解析 → 题目文本 → 调 /ai/homework/grade；<br>' +
      '③ 结果回写 ai_homework_grade 并在学习报告里引用。<br>' +
      '目前本卡片只做交互框架，不会真的提交或写库。需要立即体验真 AI 评分，请切到「💻 提交代码」。</div>';
  }

  function renderGrade(d, box) {
    var score = d.score == null ? '—' : d.score;
    var max = d.max_score == null ? 100 : d.max_score;
    var html = '<div class="aem-score"><b>' + esc(score) + '</b><span>/ ' + esc(max) + ' 分' +
      (d.offline ? '　·　离线规则兜底' : '　·　AI 模型评分') + '</span></div>';
    if (d.summary) html += '<div class="aem-note">' + esc(d.summary) + '</div>';

    if ((d.dimensions || []).length) {
      html += '<div class="aem-sec-t">评分维度</div>';
      d.dimensions.forEach(function (x) {
        html += '<div class="aem-dim"><b>' + esc(x.name || '维度') + '</b><span>' +
          esc(x.score == null ? '' : x.score + ' 分') +
          (x.comment ? '　' + esc(x.comment) : '') + '</span></div>';
      });
    }
    if ((d.issues || []).length) {
      html += '<div class="aem-sec-t">发现的问题</div><ul class="aem-list">';
      d.issues.forEach(function (x) {
        html += '<li>' + (x.line ? '第 ' + esc(x.line) + ' 行：' : '') + esc(x.message || x) + '</li>';
      });
      html += '</ul>';
    }
    if ((d.suggestions || []).length) {
      html += '<div class="aem-sec-t">修改建议</div><ul class="aem-list">';
      d.suggestions.forEach(function (x) { html += '<li>' + esc(typeof x === 'string' ? x : (x.message || x)) + '</li>'; });
      html += '</ul>';
    }
    if ((d.knowledge_points || []).length) {
      html += '<div class="aem-sec-t">涉及知识点</div>';
      d.knowledge_points.forEach(function (x) {
        var name = typeof x === 'string' ? x : (x.name || '');
        if (name) html += '<span class="aem-tag">' + esc(name) + '</span>';
      });
    }
    html += '<div class="aem-note">评分依据评分标准（rubric）；你的学习偏好不影响分数。' +
      '结果已写入 ai_homework_grade，并回写知识点掌握度供学习报告使用。</div>';
    box.innerHTML = html;
  }

  // ================================================================== 学习报告
  // 报告历史与页面自带的「保存学习计划」完全独立：每个用户一份 localStorage 列表，
  // 每次生成后单独追加一条快照，不会被新报告替换；可查看、可删除（二次确认）。
  function reportStore() {
    var key = 'lp_ai_reports_v1_' + uid();
    return {
      list: function () {
        try {
          var arr = JSON.parse(localStorage.getItem(key) || '[]');
          return Array.isArray(arr) ? arr : [];
        } catch (e) { return []; }
      },
      write: function (arr) {
        try { localStorage.setItem(key, JSON.stringify(arr)); return true; }
        catch (e) { toast('本地存储写入失败：' + e.message); return false; }
      },
      save: function (item) {
        var arr = this.list();
        arr.unshift(item);
        return this.write(arr);
      },
      get: function (id) {
        var found = null;
        this.list().forEach(function (x) { if (String(x.id) === String(id)) found = x; });
        return found;
      },
      remove: function (id) {
        return this.write(this.list().filter(function (x) { return String(x.id) !== String(id); }));
      }
    };
  }

  function ensureReportBtn() {
    if (!onPlan()) return;
    var h1 = findH1('我的学习计划');
    if (!h1) return;
    if ($('aem-report-btn')) return;
    var btn = document.createElement('button');
    btn.id = 'aem-report-btn'; btn.className = 'aem-report-btn'; btn.type = 'button';
    btn.innerHTML = '📊 学习报告';
    btn.title = '查看周 / 月学习报告（真实数据库聚合）';
    btn.onclick = openReport;
    if (h1.parentNode) h1.parentNode.insertBefore(btn, h1.nextSibling);
    else document.body.appendChild(btn);
  }

  var genPeriod = 'week';

  // 打开学习报告：先展示「立即生成报告」入口 + 历史报告，而不是一打开就生成
  function openReport() {
    var mask = $('aem-report-mask');
    if (!mask) {
      mask = document.createElement('div');
      mask.id = 'aem-report-mask'; mask.className = 'aem-mask';
      mask.innerHTML = '<div class="aem-card" id="aem-report-card" role="dialog" aria-modal="true"></div>';
      mask.onclick = function (e) { if (e.target === mask) mask.style.display = 'none'; };
      document.body.appendChild(mask);
    }
    mask.style.display = 'flex';
    renderReportHome();
  }

  function fmtDate(s) {
    if (!s) return '';
    var d = new Date(s);
    if (isNaN(d.getTime())) return String(s);
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' +
      String(d.getDate()).padStart(2, '0') + ' ' + String(d.getHours()).padStart(2, '0') + ':' +
      String(d.getMinutes()).padStart(2, '0');
  }

  function renderReportHome() {
    var card = $('aem-report-card'); if (!card) return;
    card.innerHTML =
      '<div class="aem-card-top"><div><h2>📊 学习报告</h2>' +
      '<p>所有数值来自真实数据库 SQL 聚合，AI 只做结构化分析。生成后可保存为独立快照，随时回看或删除。</p></div>' +
      '<button class="aem-x" id="aem-report-x">×</button></div>' +
      '<div class="aem-card-body">' +
      '<div class="aem-report-entry">' +
      '<h3>✨ 立即生成报告</h3>' +
      '<p class="aem-hint">选择时间范围，汇总学习时长、任务进度和薄弱知识点，生成一份新的学习报告。</p>' +
      '<div class="aem-tabs" style="margin-top:0">' +
      '<button class="aem-tab' + (genPeriod === 'week' ? ' on' : '') + '" id="aem-gen-week">本周</button>' +
      '<button class="aem-tab' + (genPeriod === 'month' ? ' on' : '') + '" id="aem-gen-month">本月</button>' +
      '</div>' +
      '<button class="aem-btn" id="aem-gen-btn" style="margin-top:14px">📊 点击立即生成报告</button>' +
      '<div class="aem-gen-result" id="aem-gen-result"></div></div>' +
      '<div class="aem-history" id="aem-history">' +
      '<h3>🗂 我的历史报告</h3>' +
      '<p class="aem-hint">每份报告独立保存，新报告不会覆盖旧报告；点「查看」回看当时数据，点「删除」需二次确认。</p>' +
      '<div id="aem-history-list"></div></div></div>';
    $('aem-report-x').onclick = function () { $('aem-report-mask').style.display = 'none'; };
    $('aem-gen-week').onclick = function () { setGenPeriod('week'); };
    $('aem-gen-month').onclick = function () { setGenPeriod('month'); };
    $('aem-gen-btn').onclick = generateReport;
    renderReportHistory();
  }

  function setGenPeriod(period) {
    genPeriod = period;
    var w = $('aem-gen-week'), m = $('aem-gen-month');
    if (w) w.className = 'aem-tab' + (period === 'week' ? ' on' : '');
    if (m) m.className = 'aem-tab' + (period === 'month' ? ' on' : '');
    var box = $('aem-gen-result'); if (box) box.innerHTML = '';
  }

  function generateReport() {
    var btn = $('aem-gen-btn'), box = $('aem-gen-result');
    if (!btn || !box) return;
    var period = genPeriod;
    btn.disabled = true; btn.textContent = '生成中…（约 10~30 秒）';
    box.innerHTML = '<div class="aem-loading">正在汇总真实学习数据…</div>';
    api('/ai/report?period=' + period).then(function (j) {
      btn.disabled = false; btn.textContent = '📊 点击立即生成报告';
      var d = j.data || {};
      renderReport(d, period, box);
      var bar = document.createElement('div');
      bar.style.cssText = 'margin-top:16px;display:flex;justify-content:flex-end';
      bar.innerHTML = '<button class="aem-btn" id="aem-save-report-btn">💾 保存这份报告</button>';
      box.appendChild(bar);
      $('aem-save-report-btn').onclick = function () { askSaveReport(d, period); };
      askSaveReport(d, period);
    }).catch(function (e) {
      btn.disabled = false; btn.textContent = '📊 点击立即生成报告';
      box.innerHTML = '<div class="aem-note" style="background:#fef2f2;border-color:#fecaca;' +
        'color:#b91c1c">生成失败：' + esc(e.message) + '。请确认 AI 服务已启动。</div>';
    });
  }

  function askSaveReport(d, period) {
    if ($('aem-report-save-mask')) $('aem-report-save-mask').remove();
    var mask = document.createElement('div');
    mask.id = 'aem-report-save-mask'; mask.className = 'aem-mask';
    mask.style.zIndex = '100070';
    var def = '学习报告 · ' + (period === 'week' ? '周报' : '月报') + ' · ' + fmtDate(new Date().toISOString());
    mask.innerHTML = '<div class="aem-card" style="width:min(460px,100%)" role="dialog">' +
      '<div class="aem-card-top"><div><h2>保存这份学习报告？</h2>' +
      '<p>保存后会作为一份独立报告加入历史列表，不会覆盖之前保存的报告。也可以选择「暂不保存」。</p></div>' +
      '<button class="aem-x" id="aem-rs-x">×</button></div>' +
      '<div class="aem-card-body">' +
      '<div class="aem-field"><label>报告名称</label>' +
      '<input id="aem-rs-name" value="' + esc(def) + '"></div>' +
      '<div style="display:flex;gap:10px;justify-content:flex-end">' +
      '<button class="aem-btn ghost" id="aem-rs-no">暂不保存</button>' +
      '<button class="aem-btn" id="aem-rs-yes">💾 保存报告</button></div></div></div>';
    mask.onclick = function (e) { if (e.target === mask) mask.remove(); };
    document.body.appendChild(mask);
    $('aem-rs-x').onclick = $('aem-rs-no').onclick = function () { mask.remove(); };
    $('aem-rs-yes').onclick = function () {
      var name = ($('aem-rs-name').value || '').trim() || def;
      var item = {
        id: Date.now() + '_' + Math.random().toString(36).slice(2, 7),
        title: name, period: period, created_at: new Date().toISOString(), data: d
      };
      if (reportStore().save(item)) {
        mask.remove();
        toast('报告已保存，可在「我的历史报告」中查看');
        renderReportHistory();
      }
    };
  }

  function renderReportHistory() {
    var list = $('aem-history-list'); if (!list) return;
    var items = reportStore().list();
    list.innerHTML = items.length ? items.map(function (p) {
      return '<div class="aem-report-item">' +
        '<span class="nm">📄 ' + esc(p.title || '未命名报告') +
        '<i>' + esc(p.period === 'month' ? '月报' : '周报') + ' · ' + esc(fmtDate(p.created_at)) + '</i></span>' +
        '<button class="aem-mini view" data-view="' + esc(p.id) + '">查看</button>' +
        '<button class="aem-mini del" data-del="' + esc(p.id) + '">删除</button></div>';
    }).join('') : '<div class="aem-empty">还没有保存过报告。生成后点「保存这份报告」即可留在这里。</div>';
    var vs = list.querySelectorAll('[data-view]');
    for (var i = 0; i < vs.length; i++) {
      vs[i].onclick = (function (id) {
        return function () { viewReport(id); };
      })(vs[i].getAttribute('data-view'));
    }
    var ds = list.querySelectorAll('[data-del]');
    for (var j = 0; j < ds.length; j++) {
      ds[j].onclick = (function (id) {
        return function () { confirmDeleteReport(id); };
      })(ds[j].getAttribute('data-del'));
    }
  }

  function viewReport(id) {
    var item = reportStore().get(id);
    var box = $('aem-gen-result');
    if (!item || !box) return;
    renderReport(item.data || {}, item.period || 'week', box);
    var tip = document.createElement('div');
    tip.className = 'aem-note';
    tip.style.cssText = 'margin-top:0;margin-bottom:16px;background:#f5f3ff;border-color:#ddd6fe;color:#5b21b6';
    tip.textContent = '历史快照 · 保存于 ' + fmtDate(item.created_at) + '，数值为当时的真实数据，不会随新报告改变。';
    box.insertBefore(tip, box.firstChild);
    toast('已打开历史报告：' + (item.title || '未命名报告'));
  }

  function confirmDeleteReport(id) {
    var item = reportStore().get(id);
    if (!item) return;
    if ($('aem-report-del-mask')) $('aem-report-del-mask').remove();
    var mask = document.createElement('div');
    mask.id = 'aem-report-del-mask'; mask.className = 'aem-mask';
    mask.style.zIndex = '100080';
    mask.innerHTML = '<div class="aem-card" style="width:min(440px,100%)" role="dialog">' +
      '<div class="aem-card-top"><div><h2>删除报告？</h2><p>要删除「' + esc(item.title || '该报告') +
      '」吗？删除后无法恢复；其他历史报告不受影响，选「不删除，保留」则什么都不做。</p></div></div>' +
      '<div class="aem-card-body" style="display:flex;gap:10px;flex-wrap:wrap">' +
      '<button class="aem-btn ghost" id="aem-rd-keep">不删除，保留</button>' +
      '<button class="aem-btn" id="aem-rd-yes" style="background:#dc2626;border-color:#dc2626">确认删除</button>' +
      '</div></div>';
    mask.onclick = function (e) { if (e.target === mask) mask.remove(); };
    document.body.appendChild(mask);
    $('aem-rd-keep').onclick = function () { mask.remove(); toast('已保留，没有删除任何报告'); };
    $('aem-rd-yes').onclick = function () {
      if (reportStore().remove(id)) toast('报告已删除');
      mask.remove(); renderReportHistory();
    };
  }

  function renderReport(d, period, body) {
    if (!body) return;
    var m = d.metrics || {};
    // avg_progress 数据库里就是百分数(0~100)，completion_rate 是比例(0~1)，单位不同
    var asPct = function (v) { return (v == null ? '—' : (Math.round(v * 100) / 100) + '%'); };
    var pct = function (v) { return (v == null ? '—' : Math.round(v * 100) + '%'); };
    var html = '';
    if (d.overview) html += '<div class="aem-note" style="margin-top:0;margin-bottom:16px">' + esc(d.overview) + '</div>';
    html +=
      '<div class="aem-metric">' +
      '<div><b>' + esc(m.total_study_minutes == null ? (d.total_study_minutes ?? '—') : m.total_study_minutes) + '</b><span>学习分钟</span></div>' +
      '<div><b>' + asPct(m.avg_progress == null ? d.avg_progress : m.avg_progress) + '</b><span>平均进度</span></div>' +
      '<div><b>' + pct(m.completion_rate == null ? d.completion_rate : m.completion_rate) + '</b><span>任务完成率</span></div>' +
      '</div>';
    if ((d.weak_points || []).length) {
      html += '<div class="aem-sec-t">薄弱知识点（依据真实测验记录）</div><ul class="aem-list">';
      d.weak_points.forEach(function (w) {
        var name = typeof w === 'string' ? w : (w.name || '');
        html += '<li><b>' + esc(name) + '</b>' +
          (w.evidence ? '　' + esc(w.evidence) : '') +
          (w.trend ? '　·　' + esc(w.trend) : '') + '</li>';
      });
      html += '</ul>';
    }
    if ((d.highlights || []).length) {
      html += '<div class="aem-sec-t">学习亮点</div><ul class="aem-list">';
      d.highlights.forEach(function (x) { html += '<li>' + esc(typeof x === 'string' ? x : (x.message || x)) + '</li>'; });
      html += '</ul>';
    }
    if ((d.next_week_plan || []).length) {
      html += '<div class="aem-sec-t">下一步建议</div><ul class="aem-list">';
      d.next_week_plan.forEach(function (x) { html += '<li>' + esc(typeof x === 'string' ? x : (x.action || x)) + '</li>'; });
      html += '</ul>';
    }
    if (d.advice) html += '<div class="aem-note">' + esc(d.advice) + '</div>';
    html += '<div class="aem-note">数据来源：learning_progress / plan_tasks / ai_quiz_record 等真实表；' +
      '数值由 SQL 聚合，未经模型推算。教师端可覆写 AI 结论。</div>';
    body.innerHTML = html;
  }

  // ================================================================== 今日任务：点击跳转
  // 页面自带的「今日任务」卡片只有标题和「找资源 / 标记完成」按钮，
  // 这里按任务标题从本地库取回 AI 生成的 resource_url，补一个「去学习」跳转，
  // 并让标题本身可点。不改动 Vue 原组件与登录注册。
  function todayTaskMap() {
    var m = {};
    try {
      var LP = window.__LPDB__;
      var db = LP && LP.db && LP.db();
      if (!db) return m;
      var me = localStorage.getItem('lp_user');
      var u = me ? JSON.parse(me) : {};
      var uidNum = parseInt(u.id, 10) || 3;
      var myPlans = (db.plans || []).filter(function (p) {
        return !p.user_id || p.user_id === uidNum;
      }).map(function (p) { return p.id; });
      (db.tasks || []).forEach(function (t) {
        if (!t.resource_url || myPlans.indexOf(t.plan_id) < 0) return;
        var key = String(t.title || '').replace(/（[^）]*）/g, '').trim();
        if (key) m[key] = t.resource_url;
      });
    } catch (e) { /* 读不到本地库时静默跳过 */ }
    return m;
  }

  function goStudy(url) {
    if (!url) { toast('这条任务没有配置跳转地址'); return; }
    if (url.charAt(0) === '#') location.hash = url;
    else location.href = url;
  }

  function enhanceTodayTasks() {
    var items = document.querySelectorAll('.today-item');
    if (!items.length) return;
    var map = todayTaskMap();
    if (!Object.keys(map).length) return;
    for (var i = 0; i < items.length; i++) {
      var item = items[i];
      if (item.getAttribute('data-aem-jump') === '1') continue;
      var strong = item.querySelector('strong');
      if (!strong) continue;
      var title = (strong.textContent || '').trim();
      var url = map[title];
      if (!url) {
        // 标题可能被截短：取包含关系里最长的一个匹配
        var keys = Object.keys(map).filter(function (k) { return title.indexOf(k) >= 0 || k.indexOf(title) >= 0; });
        if (keys.length) {
          keys.sort(function (a, b) { return b.length - a.length; });
          url = map[keys[0]];
        }
      }
      if (!url) continue;
      item.setAttribute('data-aem-jump', '1');
      strong.className = 'aem-today-item-title';
      (function (u) {
        strong.onclick = function (e) { e.preventDefault(); e.stopPropagation(); goStudy(u); };
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'aem-today-jump';
        btn.textContent = '去学习 →';
        btn.onclick = function (e) { e.preventDefault(); e.stopPropagation(); goStudy(u); };
        var host = strong.parentNode;
        if (host) host.appendChild(btn);
      })(url);
    }
  }

  // ------------------------------------------------------------------ 触发
  function tick() {
    try {
      build();
      if (onAi()) {
        ensureAiTabs();
        // 切走 AI 页时还原隐藏的原聊天区
      } else if (gradeView && $('aem-grade-panel')) {
        gradeView = false;
        $('aem-grade-panel').style.display = 'none';
        hideOriginalChat(false);
      }
      if (onPlan()) ensureReportBtn();
      enhanceTodayTasks();
    } catch (e) { /* 注入失败不影响原页面 */ }
  }
  window.addEventListener('hashchange', function () { setTimeout(tick, 300); });
  window.addEventListener('popstate', function () { setTimeout(tick, 300); });
  setTimeout(tick, 800);
  setInterval(tick, 500);

  window.AIExtraModules = {
    openGrade: function () { if (onAi()) switchTab(true); },
    openReport: openReport,
    reset: function () {
      var p = $('aem-grade-panel'); if (p) p.remove();
      var t = $('aem-tabs'); if (t) t.remove();
      var b = $('aem-report-btn'); if (b) b.remove();
      ['aem-report-mask', 'aem-report-save-mask', 'aem-report-del-mask'].forEach(function (id) {
        var el = $(id); if (el) el.remove();
      });
      hideOriginalChat(false);
      gradeView = false; built = false;
      if ($('aem-style')) $('aem-style').remove();
    }
  };
})();
