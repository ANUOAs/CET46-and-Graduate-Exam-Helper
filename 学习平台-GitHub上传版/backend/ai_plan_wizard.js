/* ===========================================================================
 * 学研课堂 · 首次进入「学习计划」的 AI 定制向导
 * ---------------------------------------------------------------------------
 * 交互契约（对齐《AI学习助手-个性化设计方案》11.2 六阶段）：
 *
 *   第一次打开 #/plan  →  弹出卡片问「要不要按 AI 建议定制」（页面右上角无任何 AI 入口）
 *     选「否」：关掉卡片、写下已选择标记、不发任何 AI 请求、不碰任何计划，以后也不再弹。
 *     选「是」：分步问卷
 *       ① 考试目标（考研 / 四级 / 六级）
 *       ② 考研选目标专业 + 想学的板块（多选）；四六级选单词/语法/听力/阅读/写作/翻译（多选）
 *       ③ 设计方案 11.2 的主观约束（目标模式 / 每日分钟 / 考试日期 / 优先模块）
 *          + 连接状态、模型与答疑风格（不再放右上角，避免挡住登录）
 *       → 调 /ai/plan/generate?preview=1，板块按用户所选生成，数值由真实 SQLite 聚合，
 *         LLM 只排任务，且只返回预览、不写学习计划表；
 *       → 展示诊断、数据依据、按板块分组的逐条任务卡；
 *       → 用户三选一：采纳并启用 / 部分采纳 / 保留原计划（可记原因），
 *         只有这一步才写库（/ai/plan/onboard/decide）。
 *
 *   桌面双击版：采纳后同步写进页面自带 __LPDB__，刷新即可在计划页看到；
 *   完整平台版：采纳后刷新，Vue 从后端 /api/v1/plans 读同一份 SQLite。
 *
 * 由 build_ai_ui.py 内联注入；只依赖浏览器原生 API，不依赖 Vue / 任何库。
 * =========================================================================== */
(function () {
  'use strict';

  // 双击打开（file://）连本机 8020；通过网址版 / 局域网 / 公网访问时走同源 /ai/*，
  // 这样一个网页既能本地双击，也能挂到任意域名下。
  var AI_BASE = window.__AI_BASE__ || (location.protocol === 'file:'
    ? 'http://127.0.0.1:8020' : location.origin);
  var CFG = { base: AI_BASE, token: 'demo-token' };
  var KEY_SEEN = 'lp_ai_wizard_seen_v1';
  var KEY_OPTS = 'lp_ai_options_v1';

  var MODELS = [
    { v: 'deepseek-flash', label: 'deepseek-flash · 快速（约 10 秒）' },
    { v: 'deepseek-v4-pro', label: 'deepseek-v4-pro · 深度（约 30 秒）' },
    { v: '', label: '跟随服务端默认' }
  ];
  var STYLES = [
    { v: '', label: '自动（按我的学习数据判断）' },
    { v: '详细拆解', label: '详细拆解 · 分步 + 例子 + 自测小题' },
    { v: '简洁速答', label: '简洁速答 · 先给结论，少铺陈' },
    { v: '深度拓展', label: '深度拓展 · 关联考点 + 延伸题' }
  ];
  var MODES = ['夯实基础', '冲刺提分', '补薄弱点'];
  var MINUTES = [30, 45, 60, 90];
  var REASONS = ['时间不够', '难度不合适', '已有安排', '不认同诊断', '其他'];

  // 问卷选项：考试目标 → 考研专业 → 小分类科目。
  // 重要（用户明确纠错）：选完专业后只显示这个专业真正要考的科目。
  //   公共课（政治 / 英语）所有专业都有；数学只给需要考数学的专业；
  //   医学、法学不考数学，所以「数学」不会出现在它们的列表里。
  var GOALS = [
    { v: '考研', label: '考研', desc: '先选目标专业，再挑这个专业要考的科目' },
    { v: '四级', label: '英语四级', desc: '按单词 / 语法 / 听力 / 阅读 / 写作 / 翻译拆' },
    { v: '六级', label: '英语六级', desc: '按六级题型与能力板块拆' }
  ];
  var PUBLIC_SUBJECTS = ['政治', '英语'];
  var MATH_MAJORS = { '计算机': 1, '电子信息': 1, '机械': 1, '经管': 1 };
  var MAJOR_CORE = {
    '计算机': ['数据结构', '计算机组成原理', '计算机网络', '操作系统', '数据库'],
    '电子信息': ['电路与模拟电子', '数字电路', '信号与系统', '通信原理'],
    '机械': ['机械原理', '机械设计', '工程力学'],
    '法学': ['法理学', '民法', '刑法', '宪法与行政法'],
    '经管': ['微观经济学', '宏观经济学', '管理学'],
    '医学': ['基础医学', '临床医学', '医学综合'],
    '其他专业': ['专业基础', '真题专项']
  };
  // 默认只勾「这个专业要考的专业课（需要数学的带上数学）」；政治 / 英语是可选公共课，
  // 用户勾了才排进计划。这样只选「医学」时，AI 计划里不会自己冒出英语 / 数学。
  function defaultSubjectsForMajor(major) {
    var out = [];
    if (MATH_MAJORS[major]) out.push('数学');
    return out.concat(MAJOR_CORE[major] || MAJOR_CORE['其他专业']);
  }
  function allSubjectsForMajor(major) {
    return PUBLIC_SUBJECTS.concat(defaultSubjectsForMajor(major));
  }
  function subjectsForMajor(major) { return allSubjectsForMajor(major); }
  function subjectGroups(major) {
    var groups = [{ label: '公共课（可选：勾选才会排进计划）', subs: PUBLIC_SUBJECTS.slice() }];
    if (MATH_MAJORS[major]) groups.push({ label: '数学（这个专业要考，默认勾选）', subs: ['数学'] });
    groups.push({ label: '专业课（默认勾选）', subs: (MAJOR_CORE[major] || MAJOR_CORE['其他专业']).slice() });
    return groups;
  }
  var CET_SUBJECTS = {
    '四级': ['单词', '语法', '听力', '阅读', '写作', '翻译'],
    '六级': ['单词', '语法', '听力', '阅读', '写作', '翻译']
  };
  var SUBJECT_REASON = {
    '单词': ['高频核心词', '熟词僻义', '词组搭配', '同义替换'],
    '语法': ['时态与语态', '从句结构', '长难句拆解'],
    '听力': ['短篇新闻', '长对话', '主旨与推断'],
    '阅读': ['选词填空', '长篇阅读匹配', '仔细阅读'],
    '写作': ['三段式结构', '连接词与过渡', '高分句型'],
    '翻译': ['段落汉译英', '中国文化词汇', '长句拆分']
  };

  var CSS = [
    '.aiw-choices{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:6px;}',
    '@media(max-width:620px){.aiw-choices{grid-template-columns:1fr}}',
    '.aiw-choice{border:1px solid #e2e8f0;border-radius:12px;padding:16px 14px;background:#fff;',
    'cursor:pointer;transition:border-color .18s,background .18s,transform .18s;}',
    '.aiw-choice:hover{border-color:#93c5fd;transform:translateY(-2px);}',
    '.aiw-choice.on{border-color:#2563eb;background:#eff6ff;box-shadow:0 0 0 3px #dbeafe;}',
    '.aiw-choice b{display:block;font-size:15px;color:#111827;margin-bottom:6px;}',
    '.aiw-choice span{font-size:12px;color:#64748b;line-height:1.7;display:block;}',
    '.aiw-chips{display:flex;flex-wrap:wrap;gap:9px;margin-top:10px;}',
    '.aiw-chip{border:1px solid #dbe3ef;background:#fff;border-radius:999px;padding:8px 14px;',
    'font-size:13px;color:#334155;cursor:pointer;font-family:inherit;transition:all .16s;}',
    '.aiw-chip:hover{border-color:#93c5fd;}',
    '.aiw-chip.on{background:#2563eb;border-color:#2563eb;color:#fff;box-shadow:0 3px 10px rgba(37,99,235,.24);}',
    '.aiw-summary{background:#f8fafc;border:1px dashed #cbd5e1;border-radius:10px;padding:10px 13px;',
    'font-size:12.5px;color:#475569;line-height:1.8;margin-bottom:14px;}',
    '.aiw-mask{position:fixed;inset:0;z-index:100001;background:rgba(15,23,42,.46);',
    'display:flex;align-items:center;justify-content:center;padding:22px;',
    'font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",sans-serif;}',
    '.aiw-card{width:min(700px,100%);max-height:min(88vh,860px);overflow:auto;background:#fff;',
    'border-radius:18px;box-shadow:0 24px 70px rgba(15,23,42,.28);color:#1f2937;',
    'animation:aiw-in .22s ease-out;}',
    '@keyframes aiw-in{from{opacity:0;transform:translateY(14px) scale(.98)}to{opacity:1;transform:none}}',
    '.aiw-top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;',
    'padding:24px 28px 0;}',
    '.aiw-badge{display:inline-block;background:#eff6ff;color:#1d4ed8;border-radius:6px;',
    'padding:4px 10px;font-size:12px;font-weight:600;letter-spacing:.5px;margin-bottom:12px;}',
    '.aiw-top h2{margin:0;font-size:22px;line-height:1.5;font-weight:700;color:#111827;}',
    '.aiw-top p{margin:10px 0 0;font-size:13.5px;line-height:1.8;color:#6b7280;}',
    '.aiw-x{border:0;background:#f3f4f6;color:#6b7280;width:30px;height:30px;border-radius:50%;',
    'font-size:18px;line-height:1;cursor:pointer;flex:none;}',
    '.aiw-x:hover{background:#e5e7eb;}',
    '.aiw-body{padding:18px 28px 26px;}',
    '.aiw-status{display:flex;align-items:center;gap:8px;background:#f8fafc;border:1px solid #e5e7eb;',
    'border-radius:10px;padding:10px 13px;font-size:12.5px;color:#475569;margin:18px 0 4px;}',
    '.aiw-status b{color:#0f172a;font-weight:600;}',
    '.aiw-status .aiw-sd{width:8px;height:8px;border-radius:50%;background:#9ca3af;flex:none;}',
    '.aiw-status .aiw-sd.on{background:#16a34a;} .aiw-status .aiw-sd.off{background:#dc2626;}',
    '.aiw-points{margin:16px 0 0;padding:0;list-style:none;}',
    '.aiw-points li{position:relative;padding:7px 0 7px 24px;font-size:13.5px;line-height:1.75;color:#374151;}',
    '.aiw-points li:before{content:"";position:absolute;left:6px;top:15px;width:7px;height:7px;',
    'border-radius:50%;background:#3b82f6;}',
    '.aiw-sec{margin-top:20px;padding-top:16px;border-top:1px dashed #e5e7eb;}',
    '.aiw-sec h3{margin:0 0 4px;font-size:15px;color:#1d4ed8;font-weight:700;}',
    '.aiw-sec .aiw-hint{margin:0 0 14px;font-size:12.5px;color:#9ca3af;line-height:1.7;}',
    '.aiw-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px 18px;}',
    '@media(max-width:620px){.aiw-grid{grid-template-columns:1fr}}',
    '.aiw-fld label{display:block;font-size:12.5px;color:#475569;margin-bottom:6px;font-weight:600;}',
    '.aiw-fld select,.aiw-fld input{width:100%;box-sizing:border-box;border:1px solid #d1d5db;',
    'border-radius:8px;padding:9px 10px;font-size:13.5px;color:#111827;background:#fff;',
    'font-family:inherit;outline:none;}',
    '.aiw-fld select:focus,.aiw-fld input:focus{border-color:#3b82f6;box-shadow:0 0 0 3px #dbeafe;}',
    '.aiw-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:24px;align-items:center;}',
    '.aiw-btn{border:1px solid #d1d5db;background:#fff;color:#374151;border-radius:9px;',
    'padding:11px 18px;font-size:14px;font-weight:600;cursor:pointer;font-family:inherit;',
    'transition:transform .15s,box-shadow .15s,background .15s;}',
    '.aiw-btn:hover{transform:translateY(-1px);box-shadow:0 4px 12px rgba(15,23,42,.12);}',
    '.aiw-btn.primary{background:#2563eb;border-color:#2563eb;color:#fff;}',
    '.aiw-btn.primary:hover{background:#1d4ed8;}',
    '.aiw-btn.ghost{background:#f8fafc;}',
    '.aiw-btn:disabled{opacity:.55;cursor:not-allowed;transform:none;box-shadow:none;}',
    '.aiw-foot{margin-top:16px;font-size:12px;line-height:1.8;color:#9ca3af;}',
    '.aiw-spin{width:42px;height:42px;border:4px solid #dbeafe;border-top-color:#2563eb;',
    'border-radius:50%;margin:24px auto 18px;animation:aiw-rot .8s linear infinite;}',
    '@keyframes aiw-rot{to{transform:rotate(360deg)}}',
    '.aiw-loading{text-align:center;padding:18px 0 8px;}',
    '.aiw-loading h3{margin:0 0 10px;font-size:18px;color:#111827;}',
    '.aiw-loading p{margin:6px 0;font-size:13px;color:#6b7280;line-height:1.8;}',
    '.aiw-phase{display:inline-block;background:#eff6ff;color:#1d4ed8;border-radius:999px;',
    'padding:5px 14px;font-size:12.5px;min-width:180px;}',
    '.aiw-facts{background:#f0f9ff;border:1px solid #bae6fd;border-radius:10px;padding:12px 14px;',
    'font-size:12.5px;line-height:1.9;color:#0c4a6e;margin-top:18px;}',
    '.aiw-diag{background:#f8fafc;border-left:4px solid #3b82f6;border-radius:0 10px 10px 0;',
    'padding:12px 15px;margin-top:12px;font-size:13.5px;line-height:1.9;color:#334155;}',
    '.aiw-tasks{margin:16px 0 0;padding:0;list-style:none;}',
    '.aiw-task{display:flex;gap:12px;border:1px solid #e5e7eb;border-radius:11px;',
    'padding:12px 14px;margin-bottom:9px;background:#fff;}',
    '.aiw-task .aiw-n{flex:none;width:24px;height:24px;border-radius:7px;background:#eff6ff;',
    'color:#1d4ed8;font-size:12px;font-weight:700;display:flex;align-items:center;',
    'justify-content:center;margin-top:1px;}',
    '.aiw-task .aiw-main{flex:1;min-width:0;}',
    '.aiw-task strong{display:block;font-size:14px;color:#111827;line-height:1.6;}',
    '.aiw-task .aiw-meta{font-size:12px;color:#64748b;margin-top:4px;line-height:1.7;}',
    '.aiw-task .aiw-desc{font-size:12.5px;color:#475569;margin-top:5px;line-height:1.7;}',
    '.aiw-task input[type=checkbox]{width:17px;height:17px;flex:none;margin-top:3px;accent-color:#2563eb;}',
    '.aiw-phase{margin:16px 0 6px;padding:14px 16px;border:1px solid #e5e7eb;',
    'border-left:3px solid #2563eb;border-radius:11px;background:#f8fafc;}',
    '.aiw-phase h3{margin:0 0 5px;font-size:15px;color:#1e40af;line-height:1.5;}',
    '.aiw-goal{font-size:12.5px;color:#64748b;line-height:1.7;}',
    '.aiw-subs{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px;}',
    '.aiw-sub{display:inline-block;background:#eff6ff;color:#1d4ed8;border-radius:6px;',
    'padding:3px 8px;font-size:11.5px;}',
    '.aiw-jump{display:inline-block;margin-top:8px;font-size:12px;color:#2563eb;',
    'text-decoration:none;border:1px solid #bfdbfe;border-radius:7px;padding:4px 10px;',
    'background:#fff;cursor:pointer;}',
    '.aiw-jump:hover{background:#eff6ff;}',
    '.aiw-day{margin:18px 0 4px;border:1px solid #dbeafe;border-radius:13px;',
    'background:#f8fbff;overflow:hidden;}',
    '.aiw-day-hd{display:flex;align-items:center;gap:10px;flex-wrap:wrap;',
    'padding:11px 15px;background:#eff6ff;border-bottom:1px solid #dbeafe;}',
    '.aiw-day-hd b{font-size:14px;color:#1e40af;}',
    '.aiw-day-hd span{font-size:12px;color:#475569;}',
    '.aiw-day-hd .aiw-day-tag{background:#fff;border:1px solid #bfdbfe;',
    'border-radius:6px;padding:2px 8px;color:#1d4ed8;}',
    '.aiw-day-body{padding:12px 14px 4px;}',
    '.aiw-day-body .aiw-task{margin-bottom:10px;}',
    '.aiw-amount{display:inline-block;margin-left:8px;font-size:12px;color:#b45309;',
    'background:#fffbeb;border:1px solid #fde68a;border-radius:6px;padding:2px 8px;}',
    '.aiw-overview{font-size:13px;color:#1d4ed8;background:#eff6ff;border-radius:9px;',
    'padding:9px 13px;margin-bottom:6px;line-height:1.7;}',
    '.aiw-stages{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin:10px 0 4px;}',
    '@media(max-width:620px){.aiw-stages{grid-template-columns:1fr}}',
    '.aiw-stage{border:1px solid #dbeafe;border-radius:10px;background:#f8fbff;padding:9px 11px;}',
    '.aiw-stage b{display:block;font-size:13px;color:#1e40af;margin-bottom:3px;}',
    '.aiw-stage span{display:block;font-size:11.5px;color:#64748b;line-height:1.6;}',
    '.aiw-pickbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:14px 0 4px;',
    'padding:9px 12px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:9px;',
    'font-size:12.5px;color:#475569;}',
    '.aiw-pickbar b{color:#1d4ed8;}',
    '.aiw-mini{border:1px solid #cbd5e1;background:#fff;border-radius:7px;padding:4px 10px;',
    'font-size:12px;color:#334155;cursor:pointer;font-family:inherit;}',
    '.aiw-mini:hover{border-color:#93c5fd;background:#eff6ff;}',
    '.aiw-day.extra{display:none;}',
    '.aiw-day-tag.stage{background:#1d4ed8;border-color:#1d4ed8;color:#fff;}',
    '.aiw-task.off{opacity:.55;}',
    '.aiw-task-state{display:inline-block;margin-left:7px;font-size:11px;color:#16a34a;',
    'background:#f0fdf4;border:1px solid #bbf7d0;border-radius:5px;padding:1px 6px;',
    'vertical-align:middle;}',
    '.aiw-expand{display:block;width:100%;margin:10px 0 2px;padding:9px;border:1px dashed #bfdbfe;',
    'border-radius:9px;background:#f8fbff;color:#1d4ed8;font-size:12.5px;cursor:pointer;',
    'font-family:inherit;}',
    '.aiw-expand:hover{background:#eff6ff;}',
    '.aiw-decide{margin-top:20px;padding-top:16px;border-top:1px dashed #e5e7eb;}',
    '.aiw-decide h3{margin:0 0 4px;font-size:15px;color:#111827;}',
    '.aiw-decide .aiw-hint{margin:0;font-size:12.5px;color:#9ca3af;line-height:1.7;}',
    '.aiw-reason{margin-top:12px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;}',
    '.aiw-reason select{border:1px solid #d1d5db;border-radius:8px;padding:9px 10px;',
    'font-size:13px;font-family:inherit;min-width:160px;}',
    '.aiw-toast{position:fixed;right:18px;bottom:20px;z-index:100002;background:#0f172a;',
    'color:#fff;border-radius:10px;padding:12px 18px;font-size:13px;line-height:1.6;',
    'box-shadow:0 10px 30px rgba(15,23,42,.3);opacity:0;transition:opacity .25s;',
    'font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",sans-serif;}',
    '.aiw-toast.show{opacity:1;}',
    '.aiw-err{background:#fef2f2;border:1px solid #fecaca;border-radius:10px;',
    'padding:13px 15px;color:#b91c1c;font-size:13px;line-height:1.8;margin-top:16px;}',
    // 计划页标题旁的常驻入口按钮（不占右上角、不挡登录/注册）
    '.aiw-entry{display:inline-flex;align-items:center;gap:6px;margin-left:12px;',
    'border:1px solid #2563eb;background:#eff6ff;color:#1d4ed8;border-radius:999px;',
    'padding:7px 14px;font-size:13px;font-weight:600;cursor:pointer;font-family:inherit;',
    'vertical-align:middle;box-shadow:0 2px 8px rgba(37,99,235,.12);transition:all .16s;}',
    '.aiw-entry:hover{background:#2563eb;color:#fff;transform:translateY(-1px);}',
    '.aiw-entry .aiw-entry-dot{width:7px;height:7px;border-radius:50%;background:#16a34a;flex:none;}',
    '.aiw-entry-tip{margin:8px 0 0;font-size:12px;color:#94a3b8;line-height:1.7;}'
  ].join('');

  var state = {
    open: false, step: 0, first: true, busy: false,
    connected: false, model: '', aiTables: 0,
    opts: null, plan: null, phaseTimer: null, phase: 0,
    showAllDays: false, lastMajor: '',
    choice: { goal: '', major: '', subjects: [] }
  };

  // ------------------------------------------------------------------ 工具
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function $(id) { return document.getElementById(id); }
  function today(offsetDays) {
    var d = new Date(); d.setDate(d.getDate() + (offsetDays || 0));
    var m = String(d.getMonth() + 1).padStart(2, '0');
    var day = String(d.getDate()).padStart(2, '0');
    return d.getFullYear() + '-' + m + '-' + day;
  }
  function uid() {
    try {
      var u = JSON.parse(localStorage.getItem('lp_user') || 'null') || {};
      if (u.id) return parseInt(u.id, 10);
      return ({ admin: 1, teacher: 2, student: 3 })[u.username] || 3;
    } catch (e) { return 3; }
  }
  function readOpts() {
    try { return JSON.parse(localStorage.getItem(KEY_OPTS) || 'null') || {}; }
    catch (e) { return {}; }
  }
  function defaults() {
    var o = readOpts();
    var savedExam = o.exam_date || '';
    if (!savedExam || savedExam < today(0)) savedExam = today(30);
    return {
      goal: o.goal || '', major: o.major || '', subjects: o.subjects || [],
      plan_mode: o.plan_mode || '夯实基础',
      daily_minutes: parseInt(o.daily_minutes, 10) || 45,
      exam_date: savedExam,
      priority: o.priority || '按薄弱点自动',
      model: (o.model === undefined) ? 'deepseek-flash' : o.model,
      style: o.style || ''
    };
  }
  function api(path, body) {
    return fetch(CFG.base + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + CFG.token },
      body: JSON.stringify(body || {})
    }).then(function (r) {
      return r.json().then(function (j) {
        if (!r.ok || (j && j.code === 1)) throw new Error((j && j.message) || ('HTTP ' + r.status));
        return j;
      });
    });
  }
  function toast(msg) {
    var t = $('aiw-toast');
    if (!t) return;
    t.textContent = msg; t.className = 'aiw-toast show';
    setTimeout(function () { t.className = 'aiw-toast'; }, 3600);
  }
  function options(list, value, valKey, labelKey) {
    return list.map(function (x) {
      var v = typeof x === 'string' ? x : x[valKey];
      var l = typeof x === 'string' ? x : x[labelKey];
      return '<option value="' + esc(v) + '"' + (String(v) === String(value) ? ' selected' : '') + '>' + esc(l) + '</option>';
    }).join('');
  }
  function setSeen() {
    try { localStorage.setItem(KEY_SEEN, '1'); } catch (e) {}
  }
  function seen() {
    try { return localStorage.getItem(KEY_SEEN) === '1'; } catch (e) { return false; }
  }

  // ------------------------------------------------------------------ 骨架
  function build() {
    var st = document.createElement('style');
    st.id = 'aiw-style'; st.textContent = CSS;
    document.head.appendChild(st);

    // 右上角不放任何 AI 入口：它会挡住登录/注册。向导只在首次进入学习计划时出现。
    var mask = document.createElement('div');
    mask.id = 'aiw-mask'; mask.className = 'aiw-mask';
    mask.style.display = 'none';
    mask.innerHTML = '<div class="aiw-card" id="aiw-card" role="dialog" aria-modal="true"></div>';
    mask.onclick = function (e) { if (e.target === mask) closeWizard(); };
    document.body.appendChild(mask);

    var t = document.createElement('div');
    t.id = 'aiw-toast'; t.className = 'aiw-toast';
    document.body.appendChild(t);
  }

  // 在「我的学习计划」标题旁挂一个常驻入口按钮：
  // 用户若之前选过「否/关闭」导致首弹不再出现，随时可从这里重新打开向导。
  // 放在标题行内、不占右上角，不会挡住登录/注册。
  function ensureEntry() {
    if (!isPlanRoute()) return;
    if ($('aiw-entry')) return;                 // 幂等
    var h1s = document.querySelectorAll('h1, .title, .el-page-header__title');
    var title = null;
    for (var i = 0; i < h1s.length; i++) {
      if ((h1s[i].textContent || '').indexOf('我的学习计划') >= 0) { title = h1s[i]; break; }
    }
    if (!title) return;
    var btn = document.createElement('button');
    btn.id = 'aiw-entry'; btn.className = 'aiw-entry'; btn.type = 'button';
    btn.title = '打开 AI 定制计划向导';
    btn.innerHTML = '<span class="aiw-entry-dot"></span>AI 定制计划';
    btn.onclick = function () {
      try { localStorage.removeItem(KEY_SEEN); } catch (e) {}   // 清掉旧标记，保证每次都能打开
      openWizard(false);
    };
    // 优先插到标题后面；标题若在块容器里则追加到该容器
    if (title.parentNode) title.parentNode.insertBefore(btn, title.nextSibling);
    else document.body.appendChild(btn);
  }

  function setStatus(ok, model) {
    state.connected = !!ok;
    if (model) state.model = model;
    var s = $('aiw-status');
    if (s) s.innerHTML = statusHtml();
  }
  // 供桌面版真 AI 钩子在每次答疑后回写连接状态
  window.AIPlanWizard = window.AIPlanWizard || {};
  window.AIPlanWizard.setStatus = setStatus;
  window.AIPlanWizard.open = function () { openWizard(false); };
  window.AIPlanWizard.reset = function () {
    try { localStorage.removeItem(KEY_SEEN); } catch (e) {}
    toast('已重置：下次打开「学习计划」会重新询问');
  };

  function statusHtml() {
    if (state.connected) {
      return '<span class="aiw-sd on"></span><span>已连接真实 AI · <b>' + esc(state.model || 'deepseek') +
        '</b>　|　真实数据库：' + (state.aiTables || 0) + ' 张 AI 表　|　数值全部由数据库聚合</span>';
    }
    return '<span class="aiw-sd off"></span><span>AI 服务未启动：请先双击「学习平台-AI-双击打开.bat」或「完整平台+AI-双击启动.bat」，' +
      '启动后本窗口会自动刷新状态</span>';
  }

  function ping() {
    return fetch(CFG.base + '/healthz').then(function (r) { return r.json(); })
      .then(function (j) {
        var d = j.data || {};
        setStatus(true, d.model);
        state.aiTables = (d.ai_tables || []).length;
        if (d.available_models && d.available_models.length) {
          MODELS = d.available_models.map(function (m) {
            return { v: m, label: m + (m === 'deepseek-flash' ? ' · 快速（约 10 秒）' : ' · 深度（约 30 秒）') };
          });
          MODELS.push({ v: '', label: '跟随服务端默认' });
        }
        var s = $('aiw-status'); if (s) s.innerHTML = statusHtml();
        var btn = $('aiw-gen'); if (btn) btn.disabled = false;
      }).catch(function () {
        setStatus(false, '');
        var btn = $('aiw-gen'); if (btn) btn.disabled = true;
      });
  }

  // ------------------------------------------------------------------ 弹窗
  function openWizard(first) {
    if (state.open) return;
    state.open = true; state.first = !!first;
    state.opts = defaults();
    state.plan = null; state.busy = false;
    // 再次打开时沿用上次的选择，用户不用从头再点一遍；想改随时能改。
    var saved = state.opts || {};
    state.choice = {
      goal: saved.goal || '',
      major: (saved.major && MAJOR_CORE[saved.major]) ? saved.major : '',
      subjects: (saved.subjects || []).slice()
    };
    if (state.choice.major) {
      var valid = subjectsForMajor(state.choice.major);
      state.choice.subjects = state.choice.subjects.filter(function (s) {
        return valid.indexOf(s) >= 0;
      });
    }
    state.step = 0;  // 唯一入口：首次进入学习计划的第一张卡片
    var m = $('aiw-mask'); if (m) m.style.display = 'flex';
    render();
    ping();
  }
  function closeWizard() {
    state.open = false;
    if (state.phaseTimer) { clearInterval(state.phaseTimer); state.phaseTimer = null; }
    var m = $('aiw-mask'); if (m) m.style.display = 'none';
    setSeen();
  }

  function head(title, sub, badge) {
    return '<div class="aiw-top"><div>' +
      '<span class="aiw-badge">' + esc(badge || 'AI 学习助手') + '</span>' +
      '<h2>' + esc(title) + '</h2>' +
      (sub ? '<p>' + esc(sub) + '</p>' : '') +
      '</div><button class="aiw-x" id="aiw-x" title="关闭" aria-label="关闭">×</button></div>';
  }
  function statusBar() { return '<div class="aiw-status" id="aiw-status">' + statusHtml() + '</div>'; }

  function render() {
    if (!state.open) return;
    var card = $('aiw-card');
    if (!card) return;
    var html = '';
    if (state.step === 0) html = viewAsk();
    else if (state.step === 1) html = viewGoal();
    else if (state.step === 2) html = viewSubjects();
    else if (state.step === 3) html = viewForm();
    else if (state.step === 4) html = viewLoading();
    else if (state.step === 5) html = viewResult();
    card.innerHTML = html;
    var x = $('aiw-x');
    if (x) x.onclick = function () { closeWizard(); };
    bind();
    var jumps = card.querySelectorAll('.aiw-jump');
    for (var ji = 0; ji < jumps.length; ji++) {
      jumps[ji].onclick = function (ev) {
        ev.preventDefault(); ev.stopPropagation();
        navTo(this.getAttribute('data-url'));
      };
    }
  }

  // 任务旁的「去课程 / 去做题 / 去背词…」：先收起弹窗再跳，且不算「已问过」
  function navTo(url) {
    if (!url) return;
    state.open = false;
    if (state.phaseTimer) { clearInterval(state.phaseTimer); state.phaseTimer = null; }
    var m = $('aiw-mask'); if (m) m.style.display = 'none';
    if (url.charAt(0) === '#') location.hash = url;
    else location.href = url;
  }

  // 第 1 张卡片：先问要不要（选「否」= 完全不干预）
  function viewAsk() {
    return head('要不要让 AI 按你的学习情况定制计划？',
      '这是你第一次打开「学习计划」。先由你决定用不用 AI；这个窗口只在这里弹出，不会挡住登录或首页。',
      '学习计划 · 首次设置') +
      '<div class="aiw-body">' + statusBar() +
      '<ul class="aiw-points">' +
      '<li>先问你考什么（考研 / 四级 / 六级）、考研学哪个专业、要学哪几个板块。</li>' +
      '<li>再按你选的板块层层拆到子知识点，逐项排任务；不是只写一句「学听力」。</li>' +
      '<li>每条任务旁边都有「去课程 / 去做题 / 去背词 / 看错题」按钮，点了直接跳对应模块。</li>' +
      '<li>每天能学多久、什么时候考试、目标模式这些主观信息由你填；数据库没有这些。</li>' +
      '<li>学习时长、完成率、薄弱点全部从真实 SQLite 用 SQL 聚合，AI 不编数值。</li>' +
      '<li>先给你看预览，采纳 / 部分采纳 / 保留原计划都由你拍板，不强制生效。</li>' +
      '<li>选「否」就完全不打扰，以后也不再弹；你自己「+ 新建计划」即可。</li>' +
      '</ul>' +
      '<div class="aiw-actions">' +
      '<button class="aiw-btn ghost" id="aiw-no">否，我自己建计划</button>' +
      '<button class="aiw-btn primary" id="aiw-yes">是，按我的目标定制 →</button>' +
      '</div></div>';
  }

  // 第 2 张卡片：考试目标
  function viewGoal() {
    var cards = GOALS.map(function (g) {
      return '<div class="aiw-choice' + (state.choice.goal === g.v ? ' on' : '') +
        '" data-goal="' + esc(g.v) + '"><b>' + esc(g.label) + '</b><span>' + esc(g.desc) + '</span></div>';
    }).join('');
    return head('你想准备什么考试？', '这一步决定下一张卡片问你专业还是问你英语模块。', '第 1 步 · 选考试目标') +
      '<div class="aiw-body">' + statusBar() +
      '<div class="aiw-choices">' + cards + '</div>' +
      '<div class="aiw-actions">' +
      '<button class="aiw-btn ghost" id="aiw-back">← 返回</button>' +
      '<button class="aiw-btn primary" id="aiw-goal-next" disabled>下一步 →</button>' +
      '</div></div>';
  }

  // 第 3 张卡片：考研专业 / 四六级模块 → 小分类科目（多选）
  // 只显示当前专业要考的科目：医学没有数学，计算机才有数学。
  function viewSubjects() {
    var isKaoyan = state.choice.goal === '考研';
    var majors = Object.keys(MAJOR_CORE);
    var firstRun = isKaoyan && !state.choice.major;
    if (firstRun) state.choice.major = majors[0];
    if (isKaoyan && state.choice.major !== state.lastMajor) {
      // 首次进入或换专业：默认勾选这个专业的全部科目，用户可自行取消。
      if (!state.choice.subjects.length || state.lastMajor) {
        state.choice.subjects = defaultSubjectsForMajor(state.choice.major);
      }
      state.lastMajor = state.choice.major;
    }

    var majorHtml = isKaoyan
      ? '<div class="aiw-fld"><label>目标专业</label><select id="aiw-major">' +
        options(majors, state.choice.major) + '</select></div>' : '';

    var groupsHtml;
    if (isKaoyan) {
      groupsHtml = subjectGroups(state.choice.major).map(function (g) {
        var chips = g.subs.map(function (s) {
          var on = state.choice.subjects.indexOf(s) >= 0;
          return '<button type="button" class="aiw-chip' + (on ? ' on' : '') +
            '" data-sub="' + esc(s) + '">' + esc(s) + '</button>';
        }).join('');
        return '<div class="aiw-sec"><h3>' + esc(g.label) + '</h3>' +
          '<div class="aiw-chips">' + chips + '</div></div>';
      }).join('');
    } else {
      var pool = CET_SUBJECTS[state.choice.goal] || CET_SUBJECTS['四级'];
      var chips = pool.map(function (s) {
        var on = state.choice.subjects.indexOf(s) >= 0;
        return '<button type="button" class="aiw-chip' + (on ? ' on' : '') +
          '" data-sub="' + esc(s) + '">' + esc(s) + '</button>';
      }).join('');
      groupsHtml = '<div class="aiw-sec"><h3>想攻的板块（可多选）</h3>' +
        '<p class="aiw-hint">选中后 AI 会把每个板块拆成具体子知识点再排任务；至少选 1 个。</p>' +
        '<div class="aiw-chips">' + chips + '</div></div>';
    }

    var selected = state.choice.subjects.length;
    return head(isKaoyan ? '你考研报考哪个专业？' : '四六级想先攻哪几个板块？',
      isKaoyan
        ? '下面只显示「这个专业真正要考的科目」：计算机有数学，医学 / 法学没有数学；' +
          '政治 / 英语是可选公共课，勾选才会排进计划；没选的科目不会出现。'
        : '可多选：单词 / 语法 / 听力 / 阅读 / 写作 / 翻译。',
      '第 2 步 · 选专业与科目') +
      '<div class="aiw-body">' + statusBar() +
      '<div class="aiw-summary">考试目标：<b>' + esc(state.choice.goal) + '</b>' +
      (isKaoyan ? '　·　专业：<b>' + esc(state.choice.major) + '</b>' : '') +
      '　·　已选科目：<b>' + selected + '</b> 个</div>' +
      (majorHtml ? '<div class="aiw-grid">' + majorHtml + '</div>' : '') +
      groupsHtml +
      '<div class="aiw-actions">' +
      '<button class="aiw-btn ghost" id="aiw-back">← 返回</button>' +
      '<button class="aiw-mini" id="aiw-sub-all">全选专业课（不含公共课）</button>' +
      '<button class="aiw-mini" id="aiw-sub-none">清空</button>' +
      '<button class="aiw-btn primary" id="aiw-subjects-next" ' +
      (selected ? '' : 'disabled') + '>下一步 →</button>' +
      '</div></div>';
  }

  // 第 4 张卡片：设计方案 11.2 的主观约束 + 模型/答疑风格（不再放右上角）
  function viewForm() {
    var o = state.opts || defaults();
    var c = state.choice;
    // 优先模块只从用户刚选的科目里出：选医学就不会出现「高等数学 / 英语词汇 /
    // 四六级听力」这些没选的东西。
    var priorityList = ['按薄弱点自动'].concat(c.subjects || []);
    var summary = '考试目标：<b>' + esc(c.goal) + '</b>' +
      (c.major ? '　·　目标专业：<b>' + esc(c.major) + '</b>' : '') +
      '　·　已选科目：<b>' + esc((c.subjects || []).join('、')) + '</b>';
    return head('最后填一下你的安排，再让 AI 排计划',
      '下面都是数据库里看不到、只有你知道的主观信息；不会改动任何真实学习记录。',
      '第 3 步 · 填写意愿与模型风格') +
      '<div class="aiw-body">' + statusBar() +
      '<div class="aiw-summary">' + summary + '</div>' +
      '<div class="aiw-sec"><h3>① 你的学习意愿（AI 无法从数据库推断）</h3>' +
      '<p class="aiw-hint">这些只作为排布约束，不会替换数据库里已经发生的学习事实。</p>' +
      '<div class="aiw-grid">' +
      '<div class="aiw-fld"><label>目标模式</label><select id="aiw-mode">' + options(MODES, o.plan_mode) + '</select></div>' +
      '<div class="aiw-fld"><label>每天实际能学多久</label><select id="aiw-min">' +
      options(MINUTES.map(function (m) { return { v: m, label: m + ' 分钟 / 天' }; }), o.daily_minutes, 'v', 'label') + '</select></div>' +
      '<div class="aiw-fld"><label>考试日期（计划排到这一天）</label><input type="date" id="aiw-exam" min="' +
      today(0) + '" value="' + esc(o.exam_date) + '"></div>' +
      '<div class="aiw-fld"><label>优先模块</label><select id="aiw-prio">' +
      options(priorityList, priorityList.indexOf(o.priority) >= 0 ? o.priority : priorityList[0]) + '</select></div>' +
      '</div>' +
      '<p class="aiw-hint" id="aiw-span-hint">计划会从今天一直排到你填的考试日，按基础 / 强化 / 冲刺分段，' +
      '每 7 天一次复盘，不会只排几天。</p></div>' +
      '<div class="aiw-sec"><h3>② AI 与答疑设置</h3>' +
      '<p class="aiw-hint">连接状态、模型与答疑风格都在这里选；同时作用于智能答疑、学习报告与作业批改。页面其他地方没有 AI 入口。</p>' +
      '<div class="aiw-grid">' +
      '<div class="aiw-fld"><label>大模型</label><select id="aiw-model">' + options(MODELS, o.model, 'v', 'label') + '</select></div>' +
      '<div class="aiw-fld"><label>答疑风格</label><select id="aiw-style">' + options(STYLES, o.style, 'v', 'label') + '</select></div>' +
      '</div></div>' +
      '<div class="aiw-actions">' +
      '<button class="aiw-btn ghost" id="aiw-back">← 返回</button>' +
      '<button class="aiw-btn primary" id="aiw-gen"' + (state.connected ? '' : ' disabled') + '>生成我的计划（约 10~30 秒）</button>' +
      '</div>' +
      (state.connected ? '' : '<div class="aiw-err">AI 服务未连接，暂时不能生成。请先启动 AI 服务，窗口会自动检测到。</div>') +
      '<div class="aiw-foot">生成的是「预览」：在你点采纳之前，学习计划表一条都不会写入。</div></div>';
  }

  // 步骤 3：生成中
  function viewLoading() {
    var phases = ['读取数据库中的学习记录…', '聚合完成率、时长与薄弱知识点…', '按你的意愿排布任务并生成说明…'];
    if (state.phaseTimer) clearInterval(state.phaseTimer);
    state.phase = 0;
    state.phaseTimer = setInterval(function () {
      state.phase = (state.phase + 1) % phases.length;
      var p = $('aiw-phase'); if (p) p.textContent = phases[state.phase];
    }, 2600);
    return head('正在为你定制计划…', '数值来自真实数据库，大模型只负责排任务与写说明。', '第 4 步 · 生成中') +
      '<div class="aiw-body"><div class="aiw-loading">' +
      '<div class="aiw-spin"></div>' +
      '<h3>请稍等，不要关闭窗口</h3>' +
      '<p><span class="aiw-phase" id="aiw-phase">' + esc(phases[0]) + '</span></p>' +
      '<p>模型：' + esc(state.opts.model || '服务端默认') + '　·　真实库：' + esc(String(CFG.base)) + '</p>' +
      '</div></div>';
  }

  // 步骤 4：结果 + 按勾选加入学习计划
  function viewResult() {
    var p = state.plan || {}, d = p.data || p;
    var stats = d.stats || {};
    var facts = '数据依据：' + esc(d.stats_range || stats.period || '近 7 天') +
      '　·　实际学习 ' + esc(String(stats.total_study_minutes != null ? stats.total_study_minutes : '—')) + ' 分钟' +
      '　·　计划完成率 ' + esc(String(stats.completion_rate != null ? Math.round(stats.completion_rate * 100) + '%' : '—')) +
      '　·　薄弱知识点 ' + esc(String((stats.weak_points || []).length)) + ' 个';
    var tasks = d.tasks || [];
    var phases = d.phases || [];
    var byPhase = {};
    tasks.forEach(function (t) {
      var key = t.phase || '其他';
      (byPhase[key] = byPhase[key] || []).push(t);
    });
    if (!phases.length) {
      phases = Object.keys(byPhase).map(function (k) {
        return { name: k, subtopics: (byPhase[k] || []).map(function (t) {
          return t.subtopic || ''; }).filter(Boolean) };
      });
    }
    var subTotal = phases.reduce(function (n, x) {
      return n + ((x.subtopics || []).length);
    }, 0);

    // 每个任务给一个稳定 index：结果页按天分组时任务对象是副本，
    // 旧代码用 tasks.indexOf(副本) 会得到 -1，导致「勾选了却被当成没勾」。
    var byKey = {};
    tasks.forEach(function (t, i) {
      if (typeof t.index !== 'number' || t.index < 0 || t.index >= tasks.length) t.index = i;
      byKey[taskKey(t)] = t;
    });
    function taskKey(t) {
      return [t.date || '', t.phase || '', t.subtopic || '', t.title || ''].join('|');
    }
    function resolveTask(t) {
      if (typeof t.index === 'number' && tasks[t.index] && taskKey(tasks[t.index]) === taskKey(t)) {
        return tasks[t.index];
      }
      return byKey[taskKey(t)] || null;
    }

    var days = d.daily || [];
    if (!days.length && tasks.length) {
      var byDate = {};
      tasks.forEach(function (t) {
        var k = t.date || '待定';
        (byDate[k] = byDate[k] || []).push(t);
      });
      days = Object.keys(byDate).map(function (k, idx) {
        var list = byDate[k];
        return { date: k, day_index: idx, tasks: list,
          phases: list.map(function (t) { return t.phase || ''; }).filter(Boolean),
          total_minutes: list.reduce(function (n, t) { return n + (parseInt(t.minutes, 10) || 0); }, 0) };
      });
    }

    var sched = d.schedule || {};
    var totalDays = sched.total_days || days.length || 0;
    var exam = sched.exam_date || (d.constraints && d.constraints.exam_date) || '';
    var stages = d.stages || sched.stages || [];
    var overview = '考试日期 ' + (exam || '—') + '　·　共 ' + totalDays + ' 天' +
      '　·　任务 ' + tasks.length + ' 条' +
      '　·　每天约 ' + (sched.daily_minutes || '—') + ' 分钟';
    var stageHtml = stages.length ? '<div class="aiw-stages">' + stages.map(function (st) {
      return '<div class="aiw-stage"><b>' + esc(st.name) + ' · ' + esc(String(st.days)) + ' 天</b>' +
        '<span>' + esc(st.start) + ' → ' + esc(st.end) + '</span>' +
        '<span>' + esc(st.focus || '') + '</span></div>';
    }).join('') + '</div>' : '';

    function taskHtml(t) {
      var i = t.index;
      var meta = [t.subtopic || t.knowledge_point || '']
        .filter(Boolean).map(esc).join('　·　');
      var amount = t.amount
        ? '<span class="aiw-amount">建议量：' + esc(t.amount) + '</span>' : '';
      var mins = t.minutes ? '　·　约 ' + esc(String(t.minutes)) + ' 分钟' : '';
      var jump = t.resource_url
        ? '<span class="aiw-jump" data-url="' + esc(t.resource_url) + '">' +
          esc(t.resource_label || '去学习') + ' →</span>' : '';
      return '<li class="aiw-task" data-task-i="' + i + '">' +
        '<label style="display:flex;gap:12px;align-items:flex-start;cursor:pointer;width:100%">' +
        '<input type="checkbox" class="aiw-task-ck" data-i="' + i + '" checked>' +
        '<span class="aiw-n">' + (i + 1) + '</span>' +
        '<span class="aiw-main"><strong>' + esc(t.title || '学习任务') + amount +
        '<span class="aiw-task-state">会加入学习计划</span></strong>' +
        '<span class="aiw-meta">' + meta + mins + '</span>' +
        (t.description ? '<div class="aiw-desc">' + esc(t.description) + '</div>' : '') +
        jump + '</span></label></li>';
    }

    var dayHtml = days.map(function (day, idx) {
      var list = (day.tasks || []).map(resolveTask).filter(Boolean);
      if (!list.length) return '';
      var tags = (day.phases || []).map(function (ph) {
        return '<span class="aiw-day-tag">' + esc(ph) + '</span>'; }).join('');
      var stageTag = day.stage
        ? '<span class="aiw-day-tag stage">' + esc(day.stage) + '</span>' : '';
      var todayTag = (day.date === today(0))
        ? '<span class="aiw-day-tag">今天</span>' : '';
      var mins = day.total_minutes ? ' · 共约 ' + esc(String(day.total_minutes)) + ' 分钟' : '';
      var stageDay = day.stage_day ? ' · 阶段第 ' + esc(String(day.stage_day)) + '/' +
        esc(String(day.stage_days)) + ' 天' : '';
      return '<div class="aiw-day' + (idx >= 14 ? ' extra' : '') + '"><div class="aiw-day-hd">' +
        '<b>第 ' + (idx + 1) + ' 天 · ' + esc(day.date || '待定') + '</b>' + stageTag + todayTag + tags +
        '<span>' + list.length + ' 条任务' + mins + stageDay + '</span></div>' +
        '<div class="aiw-day-body"><ul class="aiw-tasks">' +
        list.map(taskHtml).join('') + '</ul></div></div>';
    }).join('');

    // 兜底：服务端没给日期时仍按板块展示
    var phaseHtml = days.length ? '' : phases.map(function (ph) {
      var subs = (ph.subtopics || []).map(function (s) {
        return '<span class="aiw-sub">' + esc(s) + '</span>'; }).join('');
      var own = byPhase[ph.name] || [];
      return '<div class="aiw-phase"><h3>' + esc(ph.name || '学习板块') + '</h3>' +
        (ph.goal ? '<div class="aiw-goal">' + esc(ph.goal) + '</div>' : '') +
        (subs ? '<div class="aiw-subs">' + subs + '</div>' : '') +
        (own.length ? '<ul class="aiw-tasks">' + own.map(taskHtml).join('') + '</ul>' : '') +
        '</div>';
    }).join('');

    var expandHtml = days.length > 14
      ? '<button type="button" class="aiw-expand" id="aiw-expand">展开全部 ' + days.length +
        ' 天（现在只显示前 14 天）</button>' : '';

    return head('AI 已按你的考试日期排好 ' + totalDays + ' 天计划（尚未生效）',
      '从今天排到 ' + (exam || '考试日') + '，按基础 / 强化 / 冲刺分段，每 7 天一次复盘。' +
      '勾选的任务会加入学习计划，不想加就取消勾选。',
      '第 5 步 · 加入学习计划') +
      '<div class="aiw-body">' + statusBar() +
      '<div class="aiw-summary">目标：<b>' + esc((d.constraints && d.constraints.goal) || state.choice.goal || '—') +
      '</b>' + ((d.constraints && d.constraints.major) || state.choice.major
        ? '　·　专业：<b>' + esc((d.constraints && d.constraints.major) || state.choice.major) + '</b>' : '') +
      '　·　科目：<b>' + esc(((d.constraints && d.constraints.subjects) || state.choice.subjects || []).join('、')) +
      '</b></div>' +
      '<div class="aiw-facts">' + facts + '<br>计划：' + esc(overview) +
      '　·　模型：' + esc(d.model_used || state.opts.model || 'deepseek') + '</div>' +
      (d.diagnosis ? '<div class="aiw-diag">' + esc(d.diagnosis) + '</div>' : '') +
      stageHtml +
      (dayHtml || phaseHtml || '<div class="aiw-diag">模型没有返回任务，请返回重试。</div>') +
      expandHtml +
      '<div class="aiw-decide"><h3>要把计划加入学习计划吗？</h3>' +
      '<p class="aiw-hint">勾选框保留：<b>勾上的任务会加入学习计划</b>；默认全选，不想加入的取消勾选即可。' +
      '点「加入学习计划」只写入勾选的任务，旧计划会归档，仍可回滚。</p>' +
      '<div class="aiw-pickbar"><span>已选 <b id="aiw-picked">0</b> / ' + tasks.length +
      ' 条 · 勾上的会加入学习计划</span>' +
      '<button type="button" class="aiw-mini" id="aiw-check-all">全选</button>' +
      '<button type="button" class="aiw-mini" id="aiw-check-none">全不选</button></div>' +
      '<div class="aiw-actions">' +
      '<button class="aiw-btn primary" id="aiw-accept">加入学习计划（已选 0 条）</button>' +
      '<button class="aiw-btn" id="aiw-accept-all">全部加入</button>' +
      '<button class="aiw-btn ghost" id="aiw-reject">保留原计划</button>' +
      '<button class="aiw-btn ghost" id="aiw-again">返回修改意愿</button>' +
      '</div>' +
      '<div class="aiw-reason" id="aiw-reason" style="display:none">' +
      '<span style="font-size:12.5px;color:#64748b">不采纳的原因（会回写偏好，下次不再推荐同类建议）：</span>' +
      '<select id="aiw-reason-sel">' + options(REASONS, '时间不够') + '</select>' +
      '<button class="aiw-btn" id="aiw-reason-ok">确认保留</button></div>' +
      '</div>' +
      '<div class="aiw-foot">未勾选的任务不会加入；点「保留原计划」则学习计划表零改动。' +
      '加入后任务会保留在「学习计划」和「AI 计划表」里，不会因为完成而删除。</div></div>';
  }

  // ------------------------------------------------------------------ 事件
  function bind() {
    var no = $('aiw-no');
    if (no) no.onclick = function () { closeWizard(); };  // 否：完全不干预
    var yes = $('aiw-yes');
    if (yes) yes.onclick = function () { state.step = 1; render(); };

    var goals = document.querySelectorAll('.aiw-choice[data-goal]');
    for (var gi = 0; gi < goals.length; gi++) {
      goals[gi].onclick = function () {
        var g = this.getAttribute('data-goal');
        if (state.choice.goal !== g) {
          state.choice = { goal: g, major: '', subjects: [] };
          state.lastMajor = '';
          if (g !== '考研') state.choice.subjects = (CET_SUBJECTS[g] || []).slice();
        }
        for (var k = 0; k < goals.length; k++) goals[k].className = 'aiw-choice';
        this.className = 'aiw-choice on';
        var next = $('aiw-goal-next'); if (next) next.disabled = false;
      };
    }
    var goalNext = $('aiw-goal-next');
    if (goalNext) goalNext.onclick = function () { state.step = 2; render(); };

    var major = $('aiw-major');
    if (major) major.onchange = function () {
      state.choice.major = this.value;
      state.choice.subjects = defaultSubjectsForMajor(this.value);
      state.lastMajor = this.value;
      render();
    };
    var chips = document.querySelectorAll('.aiw-chip[data-sub]');
    for (var ci = 0; ci < chips.length; ci++) {
      chips[ci].onclick = function () {
        var s = this.getAttribute('data-sub');
        var at = state.choice.subjects.indexOf(s);
        if (at >= 0) state.choice.subjects.splice(at, 1);
        else state.choice.subjects.push(s);
        this.className = 'aiw-chip' + (at >= 0 ? '' : ' on');
        var nx = $('aiw-subjects-next'); if (nx) nx.disabled = !state.choice.subjects.length;
        var sum = document.querySelector('.aiw-summary b:last-of-type');
        if (sum) sum.textContent = String(state.choice.subjects.length);
      };
    }
    var subAll = $('aiw-sub-all');
    if (subAll) subAll.onclick = function () {
      state.choice.subjects = defaultSubjectsForMajor(state.choice.major);
      render();
    };
    var subNone = $('aiw-sub-none');
    if (subNone) subNone.onclick = function () {
      state.choice.subjects = [];
      render();
    };
    var subjNext = $('aiw-subjects-next');
    if (subjNext) subjNext.onclick = function () {
      if (!state.choice.subjects.length) return;
      state.opts.priority = state.choice.subjects[0];
      state.step = 3; render();
    };

    var back = $('aiw-back');
    if (back) {
      var backStep = Math.max(0, state.step - 1);
      back.onclick = function () { state.step = backStep; render(); };
    }
    var gen = $('aiw-gen');
    if (gen) gen.onclick = generate;
    var again = $('aiw-again');
    if (again) again.onclick = function () { state.step = 3; render(); ping(); };
    var exam = $('aiw-exam');
    if (exam) exam.onchange = function () { updateSpanHint(); };
    var accept = $('aiw-accept');
    if (accept) accept.onclick = function () { decide('partial'); };
    var acceptAll = $('aiw-accept-all');
    if (acceptAll) acceptAll.onclick = function () { decide('accepted'); };
    if ($('aiw-picked')) {
      refreshPicked();
      var allChecks = document.querySelectorAll('.aiw-task-ck');
      for (var ck = 0; ck < allChecks.length; ck++) {
        allChecks[ck].onchange = function () { refreshPicked(); };
      }
      var checkAll = $('aiw-check-all');
      if (checkAll) checkAll.onclick = function () {
        for (var a = 0; a < allChecks.length; a++) allChecks[a].checked = true;
        refreshPicked();
      };
      var checkNone = $('aiw-check-none');
      if (checkNone) checkNone.onclick = function () {
        for (var b = 0; b < allChecks.length; b++) allChecks[b].checked = false;
        refreshPicked();
      };
      var expand = $('aiw-expand');
      if (expand) expand.onclick = function () {
        var hidden = document.querySelectorAll('.aiw-day.extra');
        if (!hidden.length) return;
        var isHidden = (window.getComputedStyle
          ? getComputedStyle(hidden[0]).display === 'none'
          : hidden[0].style.display === 'none');
        for (var e = 0; e < hidden.length; e++) hidden[e].style.display = isHidden ? '' : 'none';
        this.textContent = isHidden
          ? '收起，只看前 14 天'
          : ('展开全部 ' + (hidden.length + 14) + ' 天（现在只显示前 14 天）');
      };
    }
    var reject = $('aiw-reject');
    if (reject) reject.onclick = function () {
      var box = $('aiw-reason');
      if (box) box.style.display = 'flex';
      toast('选一个原因后点「确认保留」，或直接关闭窗口（同样不写库）');
    };
    var rok = $('aiw-reason-ok');
    if (rok) rok.onclick = function () {
      var sel = $('aiw-reason-sel');
      decide('rejected', sel ? sel.value : '');
    };
    if ($('aiw-span-hint')) updateSpanHint();
  }

  function collectForm() {
    var o = state.opts || defaults();
    var g = function (id) { var e = $(id); return e ? e.value : null; };
    return {
      goal: state.choice.goal,
      major: state.choice.major,
      subjects: (state.choice.subjects || []).slice(),
      plan_mode: g('aiw-mode') || o.plan_mode,
      daily_minutes: parseInt(g('aiw-min'), 10) || o.daily_minutes,
      exam_date: g('aiw-exam') || o.exam_date,
      priority: g('aiw-prio') || o.priority,
      model: g('aiw-model') === null ? o.model : g('aiw-model'),
      style: g('aiw-style') === null ? o.style : g('aiw-style')
    };
  }

  function applyOptions(o) {
    state.opts = o;
    state.choice = { goal: o.goal || '', major: o.major || '', subjects: (o.subjects || []).slice() };
    try { localStorage.setItem(KEY_OPTS, JSON.stringify(o)); } catch (e) {}
    // 桌面版真 AI 钩子读取这两个全局变量；平台版由服务端 /ai/options 记档
    window.__AI_STYLE__ = o.style || '';
    window.__AI_MODEL__ = o.model || '';
    api('/ai/options', { user_id: uid(), model: o.model || '', style: o.style || '' }).catch(function () {});
    api('/ai/prefs', {
      user_id: uid(), plan_mode: o.plan_mode,
      answer_style: o.style || 'auto'
    }).catch(function () {});
  }

  // 课程上下文也要跟用户选的目标走：考研数据结构 → 408 课程(id=6)，
  // 四六级 → 对应级别课程；旧版写死 course_id:1（四级课）会把上下文带偏。
  function pickCourseId(o) {
    try {
      var list = (window.__LP_COURSE_CATALOG__ || {}).courses || [];
      var pool = list.filter(function (c) {
        if (o.goal === '考研') return c.direction === '考研';
        if (o.goal === '四级' || o.goal === '六级') return c.category === o.goal;
        return false;
      });
      var subs = o.subjects || [];
      if (subs.length) {
        var hit = pool.filter(function (c) {
          var text = c.title + ' ' + (c.chapters || []).map(function (ch) {
            return (ch.title || '') + ' ' + (ch.lessons || []).join(' ');
          }).join(' ');
          return subs.some(function (s) { return text.indexOf(s) >= 0; });
        });
        // 找不到与所选科目匹配的课程就返回 null，不要拿第一门考研课
        // （高数）冒充医学 / 法学的课程上下文。
        return hit.length ? hit[0].id : null;
      }
      return pool.length ? pool[0].id : null;
    } catch (e) { return null; }
  }

  function generate() {
    if (state.busy) return;
    var o = collectForm();
    if (!o.goal) { toast('请先选择考试目标'); return; }
    if (!o.subjects || !o.subjects.length) { toast('请至少选择一个科目'); return; }
    if (!o.exam_date) { toast('请填写考试日期，AI 会按这个日期排计划'); return; }
    if (o.exam_date < today(0)) { toast('考试日期不能早于今天，请重新选择'); return; }
    applyOptions(o);
    state.busy = true; state.step = 4; render();
    api('/ai/plan/generate', {
      user_id: uid(), preview: true, course_id: pickCourseId(o),
      goal: o.goal, major: o.major, subjects: o.subjects,
      plan_mode: o.plan_mode, daily_minutes: o.daily_minutes,
      exam_date: o.exam_date, priority: o.priority,
      model: o.model || null
    }).then(function (j) {
      state.plan = j && j.data ? j.data : null;
      state.busy = false;
      if (state.phaseTimer) { clearInterval(state.phaseTimer); state.phaseTimer = null; }
      state.step = 5; render();
    }).catch(function (e) {
      state.busy = false;
      if (state.phaseTimer) { clearInterval(state.phaseTimer); state.phaseTimer = null; }
      state.step = 3; render();
      var card = $('aiw-card');
      if (card) {
        var div = document.createElement('div');
        div.className = 'aiw-err';
        div.textContent = '生成失败：' + (e && e.message ? e.message : e) + '。请确认 AI 服务已启动后重试。';
        card.querySelector('.aiw-body').appendChild(div);
      }
    });
  }

  function checkedIndexes() {
    var out = [], seen = {};
    var ck = document.querySelectorAll('.aiw-task-ck');
    for (var i = 0; i < ck.length; i++) {
      if (!ck[i].checked) continue;
      var n = parseInt(ck[i].getAttribute('data-i'), 10);
      if (isNaN(n) || n < 0 || seen[n]) continue;
      seen[n] = true; out.push(n);
    }
    return out;
  }

  // 勾选数量 + 按钮文案实时更新：勾上的任务会加入学习计划。
  function refreshPicked() {
    var all = document.querySelectorAll('.aiw-task-ck');
    var idx = checkedIndexes();
    var el = $('aiw-picked');
    if (el) el.textContent = String(idx.length);
    var accept = $('aiw-accept');
    if (accept) {
      accept.textContent = '加入学习计划（已选 ' + idx.length + ' 条）';
      accept.disabled = idx.length === 0;
    }
    var tasks = document.querySelectorAll('.aiw-task');
    for (var i = 0; i < tasks.length; i++) {
      var box = tasks[i].querySelector('.aiw-task-ck');
      var on = !!(box && box.checked);
      tasks[i].className = 'aiw-task' + (on ? '' : ' off');
      var stateEl = tasks[i].querySelector('.aiw-task-state');
      if (stateEl) stateEl.textContent = on ? '会加入学习计划' : '不加入';
    }
    return all.length;
  }

  function updateSpanHint() {
    var el = $('aiw-span-hint');
    var exam = $('aiw-exam');
    if (!el || !exam) return;
    var v = exam.value;
    if (!v) { el.textContent = '请选择考试日期，计划会一直排到那一天。'; return; }
    var now = new Date(); now.setHours(0, 0, 0, 0);
    var target = new Date(v + 'T00:00:00');
    var days = Math.round((target - now) / 86400000) + 1;
    if (days < 1) {
      el.textContent = '考试日期不能早于今天，请重新选择。';
      el.style.color = '#b91c1c';
    } else {
      el.textContent = '计划会从今天（' + today(0) + '）一直排到 ' + v + '，共 ' + days +
        ' 天；按基础 / 强化 / 冲刺分段，每 7 天一次复盘，不会只排几天。';
      el.style.color = '';
    }
  }

  function decide(decision, rejectReason) {
    if (state.busy) return;
    var idx = checkedIndexes();
    if (decision === 'partial' && !idx.length) {
      toast('还没有勾选任务：不想加的任务取消勾选，想加就勾上；或者点「保留原计划」'); return;
    }
    var d = (state.plan && state.plan.data) ? state.plan.data : (state.plan || {});
    state.busy = true;
    var btns = document.querySelectorAll('.aiw-decide .aiw-btn');
    for (var i = 0; i < btns.length; i++) btns[i].disabled = true;
    api('/ai/plan/onboard/decide', {
      user_id: uid(), plan: d, decision: decision,
      accepted_indexes: decision === 'partial' ? idx : [],
      reject_reason: rejectReason || ''
    }).then(function (j) {
      state.busy = false;
      var data = (j && j.data) || {};
      setSeen();
      if (decision !== 'rejected' && data.applied > 0) {
        // 按任务自带的稳定 index 取「勾选的」任务；不能用数组下标，
        // 因为结果页按天分组后任务对象是副本，旧代码在这里会错位。
        var kept = decision === 'partial'
          ? (d.tasks || []).filter(function (t) {
              var i = (typeof t.index === 'number') ? t.index : (d.tasks || []).indexOf(t);
              return idx.indexOf(i) >= 0;
            })
          : (d.tasks || []);
        bridgeToLocalDB(d, kept, data.created_task_ids || [], data.active_plan_id);
        // 桌面双击版：同步写进页面自带数据库，并记录服务端任务 id 供计划表回写
        toast('已把 ' + data.applied + ' 条任务加入学习计划，正在刷新…');
        setTimeout(function () { location.reload(); }, 900);
      } else if (decision === 'partial') {
        closeWizard();
        toast('没有写入任务：勾选的任务为空，或服务端未接受。请重试');
      } else {
        closeWizard();
        toast('已保留原计划：学习计划表没有任何改动，你可以继续自己新建计划');
      }
    }).catch(function (e) {
      state.busy = false;
      for (var k = 0; k < btns.length; k++) btns[k].disabled = false;
      toast('裁决失败：' + (e && e.message ? e.message : e));
    });
  }

  // 桌面双击版把采纳后的计划写进页面自带 __LPDB__（localStorage 库）
  function bridgeToLocalDB(plan, tasks, serverTaskIds, serverPlanId) {
    var LPDB = window.__LPDB__;
    if (!LPDB || !LPDB.db || !LPDB.save) return false;
    try {
      var db = LPDB.db();
      if (!db) return false;
      db.plans = db.plans || []; db.tasks = db.tasks || [];
      var nextId = function (arr) {
        return arr.reduce(function (m, x) { return Math.max(m, parseInt(x.id, 10) || 0); }, 0) + 1;
      };
      var u = JSON.parse(localStorage.getItem('lp_user') || 'null') || {};
      var me = parseInt(u.id, 10) || 3;

      // 采纳新版计划时，先把旧的 AI 计划和它的任务清掉：
      // 页面自带的「今日任务」会把该用户所有计划里今天的任务都列出来，
      // 旧计划不清就会和新计划叠出一堆同名任务（服务端此时也会归档旧计划）。
      var oldAiIds = {};
      (db.plans || []).forEach(function (p) {
        if (p.source === 'ai' && (!p.user_id || p.user_id === me)) oldAiIds[String(p.id)] = true;
      });
      db.plans = (db.plans || []).filter(function (p) { return !oldAiIds[String(p.id)]; });
      db.tasks = (db.tasks || []).filter(function (t) { return !oldAiIds[String(t.plan_id)]; });

      // 同一天同一内容只留一条；不同日期重复（如每天背单词）必须保留。
      var seen = {};
      var uniqueTasks = (tasks || []).filter(function (t) {
        // 与服务端 _dedupe_task_dicts 用同一套 key，保证 created_task_ids 顺序对齐
        var base = String(t.title || '').replace(/[（(][^）)]*[）)]/g, '').replace(/\s+/g, '');
        var key = base + '|' + String(t.subtopic || '') + '|' + String(t.date || '');
        if (seen[key]) return false;
        seen[key] = true;
        return true;
      });

      var pid = nextId(db.plans);
      var exam = (plan.constraints && plan.constraints.exam_date) || '';
      db.plans.push({
        id: pid, server_id: serverPlanId || null, user_id: parseInt(u.id, 10) || 3,
        title: plan.title || 'AI 定制学习计划', source: 'ai',
        start_date: today(0), end_date: exam || null,
        status: 'active', created_at: new Date().toISOString()
      });
      var snapshotTasks = [];
      uniqueTasks.forEach(function (t, i) {
        var title = t.title || '学习任务';
        var amount = t.amount || '';
        if (amount && title.indexOf(amount) < 0) title = title + '（' + amount + '）';
        var row = {
          id: nextId(db.tasks), plan_id: pid,
          server_task_id: (serverTaskIds && serverTaskIds[i]) || null,
          title: title, description: t.description || null,
          resource_url: t.resource_url || null, course_id: t.course_id || null,
          due_date: (t.date || today(0)) + 'T00:00:00.000Z',
          status: 'pending', created_at: new Date().toISOString()
        };
        db.tasks.push(row);
        snapshotTasks.push(JSON.parse(JSON.stringify(row)));
      });
      LPDB.save();
      // 留一份 AI 原版快照：用户后续在计划表里怎么改，都能一键恢复
      try {
        localStorage.setItem('lp_ai_plan_snapshot_v1', JSON.stringify({
          plan_id: pid, server_plan_id: serverPlanId || null,
          tasks: snapshotTasks
        }));
      } catch (e) {}
      return true;
    } catch (e) { return false; }
  }

  // ------------------------------------------------------------------ 触发
  function isPlanRoute() {
    return /^#\/plan(?:[/?#]|$)/.test(location.hash || '');
  }
  function maybeShow() {
    if (!state.open && !seen() && isPlanRoute()) openWizard(true);
  }
  function init() {
    if ($('aiw-mask')) return;
    build();
    try {
      var o = readOpts();
      window.__AI_STYLE__ = o.style || '';
      window.__AI_MODEL__ = (o.model === undefined) ? 'deepseek-flash' : o.model;
    } catch (e) {}
    window.addEventListener('hashchange', function () { setTimeout(maybeShow, 260); setTimeout(ensureEntry, 300); });
    window.addEventListener('popstate', function () { setTimeout(maybeShow, 260); setTimeout(ensureEntry, 300); });
    setTimeout(function () { maybeShow(); ensureEntry(); }, 700);   // 等 Vue 把计划页渲染出来
    // Vue Router 在支持 pushState 的浏览器里用 history.pushState 改地址，
    // 不会触发 hashchange。用户「点导航进入学习计划」时必须靠轮询才能首弹。
    // maybeShow 内部已有 state.open / seen() 守卫，重复调用不会重复弹窗；
    // ensureEntry 幂等，负责在标题旁补上常驻入口按钮。
    setInterval(function () { maybeShow(); ensureEntry(); }, 400);
    ping();
    setInterval(ping, 8000);      // 服务可能比网页晚几秒就绪
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
