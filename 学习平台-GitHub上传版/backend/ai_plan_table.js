/* ===========================================================================
 * 学研课堂 · AI 计划表 + 每日任务滚动（选项式，同一天不重复）
 * ---------------------------------------------------------------------------
 * 1) 日期自然推进；新的一天如有未完成任务，询问顺延 / 重新分配 / 保持原样。
 * 2) 计划表【不让用户打字】：只从服务端目录里选「课程 / 章节 / 课时 / 学习模块」，
 *    选完系统自动带出建议量与跳转地址，直接跳到对应课程；用户不能手写标题和 URL。
 * 3) 目录来自真实 courses 表与页面真实路由，key 由前端传给服务端，
 *    服务端按 key 重新生成 resource_url，前端传来的地址一律不采信。
 * 4) 同一天同一内容只能安排一次：当天已被别的行选过的选项会置灰标「当天已安排」；
 *    换日期造成冲突会阻止并提示。保存时再兜底合并，本地库只按行写一次，不会翻倍。
 * 5) 启动时一次性修复历史重复数据（旧 AI 计划残留 + 同日同名任务），
 *    同时调用服务端 /ai/plan/dedupe 清理 SQLite 里的重复行。
 * 不依赖 Vue；由 build_ai_ui.py 内联注入。
 * ========================================================================= */
(function () {
  'use strict';

  // 双击 file:// 连 8020；网址版同源访问，自动跟随当前域名。
  var AI_BASE = window.__AI_BASE__ || (location.protocol === 'file:'
    ? 'http://127.0.0.1:8020' : location.origin);
  var CFG = { base: AI_BASE, token: 'demo-token' };
  var KEY_STATE = 'lp_ai_daily_state_v1';
  var KEY_SNAPSHOT = 'lp_ai_plan_snapshot_v1';

  // 目录不再默认四级：AI 服务没启动时，用页面里注入的真实课程目录
  // （window.__LP_COURSE_CATALOG__）按当前目标离线生成同样的选项。
  var KEY_OPTS = 'lp_ai_options_v1';
  var SUBTOPICS = {
    '政治': ['马原', '毛中特', '史纲', '思修', '时政'],
    '英语': ['阅读理解', '完形填空', '新题型', '翻译', '写作', '词汇'],
    '数学': ['高等数学', '线性代数', '概率论'],
    '数据结构': ['线性表与栈队列', '树与二叉树', '图与最短路径', '查找与排序'],
    '计算机组成原理': ['数据表示', '存储系统', '指令系统', 'CPU 与流水线'],
    '操作系统': ['进程与线程', '调度与同步', '内存管理', '文件系统'],
    '计算机网络': ['分层模型', '可靠传输', '路由与交换', '应用层协议'],
    '数据库': ['关系模型', 'SQL 与范式', '事务与并发'],
    '基础医学': ['人体解剖', '生理学', '生物化学', '病理学'],
    '临床医学': ['诊断学', '内科学', '外科学', '病例分析'],
    '医学综合': ['常见考点', '典型病例', '实验检查', '真题复盘'],
    '法理学': ['法的本体', '法的运行', '法治理论', '法与社会'],
    '民法': ['民事主体', '物权', '合同', '侵权责任'],
    '刑法': ['犯罪构成', '正当防卫', '共同犯罪', '刑罚体系'],
    '宪法与行政法': ['宪法基本原则', '公民权利', '行政行为', '行政复议'],
    '微观经济学': ['供需与弹性', '消费者行为', '生产与成本', '市场结构'],
    '宏观经济学': ['国民收入', '财政政策', '货币政策', '经济增长'],
    '管理学': ['计划与组织', '领导与激励', '控制过程', '战略管理'],
    '机械原理': ['机构运动简图', '平面连杆机构', '齿轮机构', '机械平衡'],
    '机械设计': ['零件强度', '螺纹连接', '轴与轴承', '齿轮设计'],
    '工程力学': ['静力学', '材料力学', '应力应变', '强度理论'],
    '电路与模拟电子': ['电路分析', '二极管与三极管', '运算放大器', '反馈电路'],
    '数字电路': ['逻辑代数', '组合逻辑', '时序逻辑', '存储器'],
    '信号与系统': ['连续时间信号', '傅里叶变换', '拉普拉斯变换', '系统响应'],
    '通信原理': ['调制解调', '信道编码', '数字基带传输', '差错控制'],
    '专业基础': ['核心概念', '典型题型', '综合应用'],
    '真题专项': ['分题型练习', '错题复盘', '限时训练'],
    '单词': ['高频核心词', '熟词僻义', '词组搭配', '同义替换'],
    '语法': ['时态与语态', '从句结构', '非谓语动词', '长难句拆解'],
    '听力': ['短篇新闻', '长对话', '主旨与推断', '笔记填空'],
    '阅读': ['选词填空', '长篇阅读', '仔细阅读', '词义猜测'],
    '写作': ['三段式结构', '连接词与过渡', '高分句型', '常考话题模板'],
    '翻译': ['段落汉译英', '中国文化词汇', '长句拆分', '时态与语态']
  };
  var KAOYAN_HINTS = ['数据结构', '线性表', '顺序表', '单链表', '栈队列', '二叉树',
    '最短路径', '查找与排序', '计算机组成原理', '操作系统', '计算机网络', '408',
    '基础医学', '临床医学', '医学综合', '人体解剖', '生理学', '病理学'];
  var SUBJECT_SYNONYMS = {
    '单词': ['词汇', '单词', '核心词'],
    '英语': ['英语', '考研英语', '阅读理解', '词汇'],
    '政治': ['政治', '马原', '毛中特', '史纲', '思修'],
    '数学': ['数学', '高等数学', '线性代数', '概率论'],
    '数据结构': ['数据结构', '线性表', '408'],
    '计算机组成原理': ['计算机组成原理', '组成原理', '408'],
    '计算机网络': ['计算机网络', '网络', '408'],
    '操作系统': ['操作系统', '408'],
    '阅读理解': ['阅读', '阅读理解']
  };
  var MODULE_KAOYAN = [
    ['真题', '整套限时演练', 'practice', '#/courses', '1 组练习（限时）'],
    ['错题', '错题复盘', 'mistakes', '#/report', '3 道错题复盘'],
    ['答疑', '向 AI 追问疑问', 'ai', '#/ai', '向 AI 追问 2 个疑问'],
    ['报告', '查看学习报告', 'report', '#/report', '看 1 份学习报告'],
    ['讨论', '参与学习讨论', 'community', '#/community', '参与 1 次讨论']
  ];
  var MODULE_CET = [
    ['单词', '高频核心词', 'words', '#/resources', '20 个词 + 5 个搭配'],
    ['语法', '长难句拆解', 'course', '#/courses', '1 个语法点 + 10 分钟练习'],
    ['听力', '短篇新闻精听', 'course', '#/courses', '2 篇精听 + 对答案'],
    ['阅读', '仔细阅读专项', 'practice', '#/courses', '2 篇阅读 + 生词整理'],
    ['写作', '三段式结构', 'materials', '#/resources', '1 篇 + 对照范文'],
    ['翻译', '段落汉译英', 'materials', '#/resources', '1 篇 + 对照范文'],
    ['真题', '整套限时演练', 'practice', '#/courses', '1 组练习（限时）'],
    ['错题', '错题复盘', 'mistakes', '#/report', '3 道错题复盘'],
    ['答疑', '向 AI 追问疑问', 'ai', '#/ai', '向 AI 追问 2 个疑问'],
    ['报告', '查看学习报告', 'report', '#/report', '看 1 份学习报告'],
    ['讨论', '参与学习讨论', 'community', '#/community', '参与 1 次讨论']
  ];
  var RESOURCE_LABEL = {
    course: '去课程', practice: '去做题', words: '去背词', materials: '看资料',
    mistakes: '看错题', ai: '问 AI', report: '看报告', community: '去讨论'
  };

  function readJSON(key, dft) {
    try { return JSON.parse(localStorage.getItem(key) || 'null') || dft; }
    catch (e) { return dft; }
  }
  function inferFromHints(hints) {
    var text = String(hints || '');
    // 医学任务优先判断：否则会被当成「考研 · 计算机」。
    if (/基础医学|临床医学|医学综合|人体解剖|生理学|病理学|内科学|外科学|诊断学/.test(text)) {
      var med = ['基础医学', '临床医学', '医学综合'].filter(function (k) {
        return text.indexOf(k) >= 0 || (k === '基础医学' && /解剖|生理|病理|生化/.test(text)) ||
          (k === '临床医学' && /诊断|内科|外科|病例/.test(text));
      });
      return { goal: '考研', major: '医学', subjects: med.length ? med : ['基础医学', '临床医学'] };
    }
    if (KAOYAN_HINTS.some(function (k) { return text.indexOf(k) >= 0; })) {
      var cet = { '单词': 1, '语法': 1, '听力': 1, '阅读': 1, '写作': 1, '翻译': 1 };
      var sub = Object.keys(SUBTOPICS).filter(function (k) {
        return !cet[k] && text.indexOf(k) >= 0;
      });
      return { goal: '考研', major: '计算机', subjects: sub.length ? sub.slice(0, 3) : ['数据结构'] };
    }
    if (text.indexOf('六级') >= 0) return { goal: '六级', major: '', subjects: ['单词', '阅读', '听力'] };
    if (/四级|听力|翻译|单词|长难句/.test(text)) {
      return { goal: '四级', major: '', subjects: ['单词', '语法', '听力'] };
    }
    return { goal: '', major: '', subjects: [] };
  }
  function contextOf() {
    var c = { goal: '', major: '', subjects: [], hints: '' };
    // 目标只来自向导选择（KEY_OPTS）；计划表不再提供「考研数学 / 数据结构」
    // 之类会带出其他专业的固定预设，避免医学用户切出数学。
    var raw = readJSON(KEY_OPTS, {});
    c.goal = raw.goal || ''; c.major = raw.major || '';
    c.subjects = (raw.subjects || []).slice();
    c.manual = false;
    try {
      var db = dbNow(); var plan = activePlan(db);
      if (db && plan) {
        c.hints = tasksOf(db, plan.id).slice(0, 25).map(function (t) {
          return (t.title || '') + ' ' + (t.description || '');
        }).join(' ').slice(0, 600);
      }
    } catch (e) {}
    var inferred = inferFromHints(c.hints);
    if (!c.manual && inferred.goal && (!c.goal || (inferred.goal === '考研' && c.goal !== '考研'))) {
      c.goal = inferred.goal; c.major = inferred.major; c.subjects = inferred.subjects;
      c.source = '当前计划任务';
    }
    return c;
  }
  function goalLabel(c) {
    if (!c || !c.goal) return '未识别考试目标 · 显示全部课程目录';
    var p = [c.goal];
    if (c.major) p.push(c.major);
    if (c.subjects && c.subjects.length) p.push(c.subjects.slice(0, 3).join(' / '));
    return p.join(' · ');
  }
  function courseText(co) {
    return co.title + ' ' + (co.chapters || []).map(function (ch) {
      return (ch.title || '') + ' ' + (ch.lessons || []).join(' ');
    }).join(' ');
  }
  function matchesSubject(co, subject) {
    var text = courseText(co);
    var terms = SUBJECT_SYNONYMS[subject] || [subject];
    return terms.some(function (t) { return t && text.indexOf(t) >= 0; });
  }

  function fallbackOptions(c) {
    c = c || contextOf();
    var courses = ((window.__LP_COURSE_CATALOG__ || {}).courses || []).slice();
    var goal = c.goal, subjects = c.subjects || [], opts = [];
    function add(key, group, title, subtitle, phase, subtopic, rtype, cid, url, amount) {
      opts.push({
        key: key, group: group, title: title, subtitle: subtitle,
        phase: phase, subtopic: subtopic, resource_type: rtype,
        resource_label: RESOURCE_LABEL[rtype] || '去学习', resource_url: url,
        course_id: cid || null, amount: amount || '15 分钟', minutes: 15
      });
    }
    var matched = courses.filter(function (co) {
      if (goal === '考研') return co.direction === '考研' &&
        courseText(co).indexOf('四级') < 0 && courseText(co).indexOf('六级') < 0;
      if (goal === '四级' || goal === '六级') return co.category === goal;
      return true;
    });
    // 只保留与用户所选科目匹配的课程；医学没有匹配课程时就是空，
    // 绝不把考研数学 / 408 当作「医学的课程目录」。
    if (goal && subjects.length) {
      matched = matched.filter(function (co) {
        return subjects.some(function (s) { return matchesSubject(co, s); });
      });
    }

    if (goal && subjects.length) {
      subjects.forEach(function (s) {
        var cid = null;
        var hit = matched.filter(function (co) { return matchesSubject(co, s); });
        if (hit.length) cid = hit[0].id;
        var group = '当前目标 · ' + s;
        var forms = s === '单词' ? ['words', 'practice'] : ['course', 'practice'];
        (SUBTOPICS[s] || ['核心概念', '典型例题', '错题复盘']).slice(0, 4).forEach(function (sub) {
          forms.forEach(function (rtype) {
            add('kb:' + rtype + ':' + (cid || 0) + ':' + s + ':' + sub, group,
              s + ' · ' + sub + ' · ' + (rtype === 'course' ? '知识点精讲'
                : rtype === 'words' ? '词汇专项' : '典型例题'),
              '按「' + s + ' › ' + sub + '」学习，系统自动跳到对应课程',
              s, sub, rtype, cid, cid ? '#/course/' + cid : (rtype === 'words' ? '#/resources' : '#/courses'),
              rtype === 'course' ? '15 分钟精讲' : '1 组练习（限时）');
          });
        });
      });
    }

    matched.forEach(function (co) {
      var url = '#/course/' + co.id;
      var cg = goal ? '匹配课程 · ' + co.title.slice(0, 20)
        : (co.direction === '考研' ? '考研课程' : (co.category || '站内') + '课程');
      add('course:' + co.id, cg, co.title, '进入课程详情，按章节学习',
        '课程', '课程主页', 'course', co.id, url, '15 分钟精讲');
      (co.chapters || []).slice(0, 8).forEach(function (ch, ci) {
        var phase = String(ch.title || '').replace(/^第[一二三四五六七八九十\d]+章\s*/, '') || '课程章节';
        add('chapter:' + co.id + ':' + ci, '课程章节 · ' + co.title.slice(0, 16),
          ch.title, co.title + ' · ' + (ch.lessons || []).length + ' 个课时',
          phase, '章节精讲', 'course', co.id, url, '15 分钟精讲');
        if (!goal) return;
        (ch.lessons || []).slice(0, 6).forEach(function (lt, li) {
          add('lesson:' + co.id + ':' + ci + ':' + li,
            '课程课时 · ' + co.title.slice(0, 16), lt,
            co.title + ' › ' + ch.title, phase, lt,
            /练习|作业|习题|题/.test(lt) ? 'practice' : 'course',
            co.id, url, '15 分钟精讲');
        });
      });
    });
    var mods = goal === '考研' ? MODULE_KAOYAN : MODULE_CET;
    mods.forEach(function (m) {
      add('module:' + m[2] + ':' + m[0], '通用学习模块', m[0] + ' · ' + m[1],
        '按板块进入对应资料 / 练习 / 错题 / 答疑模块',
        m[0], m[1], m[2], null, m[3], m[4]);
    });
    return opts;
  }

  var state = {
    open: false, planId: null, serverPlanId: null, deleted: [], asked: false,
    options: [], byKey: {}, groups: [], dateMin: '', dateMax: '',
    context: null, lastPlan: null
  };

  // ---------------------------------------------------------------- helpers
  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function today(offset) {
    var d = new Date(); d.setDate(d.getDate() + (offset || 0));
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') +
      '-' + String(d.getDate()).padStart(2, '0');
  }
  function date10(v) {
    var m = String(v || '').match(/(\d{4})-(\d{2})-(\d{2})/);
    return m ? m[1] + '-' + m[2] + '-' + m[3] : '';
  }
  function uid() {
    try {
      var u = JSON.parse(localStorage.getItem('lp_user') || 'null') || {};
      if (u.id) return parseInt(u.id, 10);
      return ({ admin: 1, teacher: 2, student: 3 })[u.username] || 3;
    } catch (e) { return 3; }
  }
  function api(path, body, method) {
    var opt = {
      method: method || 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + CFG.token }
    };
    if (opt.method !== 'GET') opt.body = JSON.stringify(body || {});
    return fetch(CFG.base + path, opt).then(function (r) {
      return r.json().then(function (j) {
        if (!r.ok || (j && j.code === 1)) throw new Error((j && j.message) || ('HTTP ' + r.status));
        return j;
      });
    });
  }
  function toast(msg) {
    var t = $('apt-toast');
    if (!t) {
      t = document.createElement('div'); t.id = 'apt-toast'; t.className = 'apt-toast';
      document.body.appendChild(t);
    }
    t.textContent = msg; t.className = 'apt-toast show';
    setTimeout(function () { t.className = 'apt-toast'; }, 4200);
  }
  function readState() {
    try { return JSON.parse(localStorage.getItem(KEY_STATE) || '{}') || {}; }
    catch (e) { return {}; }
  }
  function writeState(s) {
    try { localStorage.setItem(KEY_STATE, JSON.stringify(s)); } catch (e) {}
  }
  function LP() { return window.__LPDB__; }
  function dbNow() {
    var L = LP();
    if (!L || !L.db) return null;
    try { return L.db(); } catch (e) { return null; }
  }
  function activePlan(db) {
    if (!db) return null;
    var me = uid();
    var plans = (db.plans || []).filter(function (p) {
      return (!p.user_id || p.user_id === me) && p.source === 'ai' && p.status === 'active';
    });
    if (!plans.length) {
      plans = (db.plans || []).filter(function (p) {
        return (!p.user_id || p.user_id === me) && p.status === 'active';
      });
    }
    return plans.length ? plans[plans.length - 1] : null;
  }
  function tasksOf(db, planId) {
    return (db.tasks || []).filter(function (t) { return t.plan_id === planId; });
  }
  function isDone(t) {
    var s = String(t && t.status || '');
    return s === 'completed' || s === 'done' || s === '1' || (t && t.done === true);
  }
  function normTitle(s) {
    return String(s || '').replace(/（[^）]*）/g, '').replace(/\s+/g, '').trim();
  }
  function splitAmount(title) {
    var s = String(title || '');
    var m = s.match(/（([^）]*)）$/);
    if (m) return { title: s.slice(0, m.index), amount: m[1] };
    return { title: s, amount: '' };
  }
  function goStudy(url) {
    if (!url) { toast('这条任务没有配置跳转地址'); return; }
    if (url.charAt(0) === '#') location.hash = url;
    else location.href = url;
  }
  function taskRank(t) {
    return (isDone(t) ? 8 : 0) + (t.server_task_id ? 4 : 0) +
      (t.resource_url ? 2 : 0) + (t.description ? 1 : 0);
  }

  // ------------------------------------------------- 历史重复数据一次性修复
  // 旧版有两个来源：① 多次采纳留下多个 AI 计划，首页「今日任务」会把所有
  // 计划里今天的任务全列出来；② 保存计划表时旧任务没删、又 push 一份，逐次翻倍。
  function repairLocalDuplicates(showToast) {
    var db = dbNow();
    if (!db) return 0;
    var me = uid();
    var aiPlans = (db.plans || []).filter(function (p) {
      return p.source === 'ai' && (!p.user_id || p.user_id === me);
    });
    if (!aiPlans.length) return 0;
    var keep = activePlan(db);
    if (!keep || keep.source !== 'ai') keep = aiPlans[aiPlans.length - 1];
    var stale = {};
    aiPlans.forEach(function (p) {
      if (p.id !== keep.id) stale[String(p.id)] = true;
    });
    var dropped = 0, out = [], best = {};
    (db.tasks || []).forEach(function (t) {
      // 已被新版 AI 计划取代的旧计划：整份移除，避免首页重复列出
      if (stale[String(t.plan_id)]) { dropped++; return; }
      // 用户自己手工建的计划：原样保留
      if (t.plan_id !== keep.id) { out.push(t); return; }
      var k = normTitle(t.title) + '|' + date10(t.due_date);
      if (!Object.prototype.hasOwnProperty.call(best, k)) {
        best[k] = out.length; out.push(t); return;
      }
      var idx = best[k], prev = out[idx];
      dropped++;
      if (taskRank(t) > taskRank(prev)) out[idx] = t;
    });
    var changed = dropped > 0 || Object.keys(stale).length > 0;
    if (changed) {
      db.tasks = out;
      db.plans = (db.plans || []).filter(function (p) { return !stale[String(p.id)]; });
      if (LP() && LP().save) LP().save();
    }
    if (showToast && dropped) toast('已自动合并 ' + dropped + ' 条重复任务');
    return dropped;
  }

  var startupDone = false;
  function startupRepair() {
    if (startupDone) return;
    startupDone = true;
    try {
      repairLocalDuplicates(true);
      var db = dbNow(), plan = activePlan(db);
      var payload = {};
      if (plan && plan.server_id) payload.plan_id = plan.server_id;
      api('/ai/plan/dedupe', payload).catch(function () {});
    } catch (e) { /* 数据修复失败不影响页面 */ }
  }

  // ------------------------------------------------------------------ style
  function buildStyle() {
    if ($('apt-style')) return;
    var el = document.createElement('style'); el.id = 'apt-style';
    el.textContent = [
      '.apt-mask{position:fixed;inset:0;background:rgba(15,23,42,.48);z-index:3100;display:flex;',
      'align-items:center;justify-content:center;padding:18px;}',
      '.apt-card{background:#fff;border-radius:18px;width:min(1040px,96vw);max-height:90vh;',
      'display:flex;flex-direction:column;box-shadow:0 24px 70px rgba(15,23,42,.28);font-family:inherit;}',
      '.apt-card.small{width:min(620px,94vw);}',
      '.apt-hd{padding:20px 24px 14px;border-bottom:1px solid #e2e8f0;}',
      '.apt-hd h2{margin:0 0 6px;font-size:20px;color:#0f172a;}',
      '.apt-hd p{margin:0;font-size:13px;color:#64748b;line-height:1.7;}',
      '.apt-ctx{margin-top:12px;padding:10px 12px;border:1px solid #dbeafe;border-radius:10px;',
      'background:#f8fbff;display:flex;align-items:center;gap:10px;flex-wrap:wrap;',
      'font-size:12.5px;color:#475569;}',
      '.apt-ctx b{color:#1d4ed8;}',
      '.apt-ctx select{border:1px solid #cbd5e1;border-radius:8px;padding:6px 9px;',
      'font-size:12.5px;color:#0f172a;background:#fff;max-width:250px;}',
      '.apt-ctx .apt-ctx-tip{color:#94a3b8;font-size:11.5px;}',
      '.apt-body{padding:16px 24px;overflow:auto;flex:1;}',
      '.apt-foot{padding:14px 24px 20px;border-top:1px solid #e2e8f0;display:flex;gap:10px;',
      'flex-wrap:wrap;justify-content:flex-end;}',
      '.apt-btn{border:0;border-radius:10px;padding:10px 16px;font-size:14px;cursor:pointer;',
      'background:#eff6ff;color:#1d4ed8;font-weight:600;}',
      '.apt-btn:hover{background:#dbeafe;}',
      '.apt-btn.primary{background:#2563eb;color:#fff;}',
      '.apt-btn.primary:hover{background:#1d4ed8;}',
      '.apt-btn.ghost{background:#f1f5f9;color:#475569;}',
      '.apt-btn.danger{background:#fef2f2;color:#dc2626;}',
      '.apt-day{border:1px solid #dbeafe;border-radius:14px;margin-bottom:14px;background:#f8fbff;}',
      '.apt-day-hd{padding:11px 14px;display:flex;align-items:center;gap:10px;flex-wrap:wrap;',
      'border-bottom:1px solid #e0ecff;}',
      '.apt-day-hd b{color:#1e40af;font-size:14px;}',
      '.apt-day-hd span{font-size:12px;color:#64748b;}',
      '.apt-today-tag{background:#2563eb;color:#fff;border-radius:999px;padding:2px 9px;font-size:11px;}',
      '.apt-row{padding:12px 14px;border-bottom:1px solid #eef2f7;display:grid;',
      'grid-template-columns:26px minmax(220px,2fr) 150px 130px 96px 52px;gap:10px;align-items:center;}',
      '.apt-row:last-child{border-bottom:0;}',
      '@media(max-width:820px){.apt-row{grid-template-columns:24px 1fr;}',
      '.apt-row>*{grid-column:2;}',
      '.apt-row>.apt-done{grid-column:1;grid-row:1/6;}}',
      '.apt-row select{width:100%;box-sizing:border-box;border:1px solid #cbd5e1;border-radius:8px;',
      'padding:7px 9px;font-size:13px;color:#0f172a;background:#fff;}',
      '.apt-row select option:disabled{color:#94a3b8;background:#f1f5f9;}',
      '.apt-row input[type=checkbox]{width:17px;height:17px;accent-color:#2563eb;}',
      '.apt-row input[type=date]{width:100%;box-sizing:border-box;border:1px solid #cbd5e1;',
      'border-radius:8px;padding:6px 8px;font-size:12.5px;color:#0f172a;background:#fff;',
      'font-family:inherit;}',
      '.apt-row.done{background:#f8fafc;}',
      '.apt-done-tag{display:block;margin-top:3px;font-size:11px;color:#16a34a;}',
      '.apt-day-add{margin-left:auto;border:1px solid #bfdbfe;background:#fff;color:#1d4ed8;',
      'border-radius:8px;padding:5px 10px;font-size:12px;font-weight:600;cursor:pointer;',
      'font-family:inherit;white-space:nowrap;}',
      '.apt-day-add:hover{background:#2563eb;border-color:#2563eb;color:#fff;}',
      '.apt-amount{font-size:12px;color:#475569;line-height:1.5;}',
      '.apt-dest{display:block;font-size:11px;color:#94a3b8;margin-top:2px;}',
      '.apt-go{border:0;border-radius:8px;background:#2563eb;color:#fff;padding:8px 6px;',
      'font-size:12px;font-weight:600;cursor:pointer;white-space:nowrap;}',
      '.apt-go:hover{background:#1d4ed8;}',
      '.apt-go:disabled{background:#cbd5e1;cursor:not-allowed;}',
      '.apt-del{border:0;background:none;color:#dc2626;cursor:pointer;font-size:13px;}',
      '.apt-hint{margin:12px 24px;padding:10px 14px;border-radius:10px;background:#fffbeb;',
      'border:1px solid #fde68a;color:#92400e;font-size:12px;line-height:1.7;}',
      '.apt-entry{position:fixed;right:18px;bottom:18px;z-index:1800;border:0;border-radius:999px;',
      'padding:11px 16px;background:#2563eb;color:#fff;font-size:13px;font-weight:700;',
      'box-shadow:0 8px 24px rgba(37,99,235,.32);cursor:pointer;}',
      '.apt-entry:hover{background:#1d4ed8;}',
      '.apt-home-hint{margin:10px 0;padding:10px 14px;border-radius:10px;background:#f0f9ff;',
      'border:1px solid #bae6fd;color:#075985;font-size:12px;line-height:1.7;}',
      '.apt-toast{position:fixed;left:50%;bottom:36px;transform:translateX(-50%) translateY(20px);',
      'background:#0f172a;color:#fff;padding:10px 18px;border-radius:10px;font-size:13px;',
      'opacity:0;pointer-events:none;transition:.25s;z-index:4200;}',
      '.apt-toast.show{opacity:1;transform:translateX(-50%) translateY(0);}',
      '.apt-choice{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:14px;}',
      '@media(max-width:620px){.apt-choice{grid-template-columns:1fr;}}',
      '.apt-opt{border:1px solid #e2e8f0;border-radius:12px;padding:15px 13px;background:#fff;',
      'cursor:pointer;transition:.18s;}',
      '.apt-opt:hover{border-color:#93c5fd;background:#f8fbff;transform:translateY(-2px);}',
      '.apt-opt b{display:block;font-size:14px;color:#0f172a;margin-bottom:6px;}',
      '.apt-opt span{font-size:12px;color:#64748b;line-height:1.6;}'
    ].join('\n');
    document.head.appendChild(el);
  }

  // -------------------------------------------------------------- 目录选项
  function setOptions(opts, ctx) {
    var local = contextOf();
    state.options = (opts && opts.length) ? opts : fallbackOptions(local);
    state.context = ctx || local;
    state.byKey = {};
    state.options.forEach(function (o) { state.byKey[o.key] = o; });
    state.groups = [];
    state.options.forEach(function (o) {
      if (state.groups.indexOf(o.group) < 0) state.groups.push(o.group);
    });
  }
  function loadOptions(done) {
    var c = contextOf();
    var q = '/ai/plan/options?goal=' + encodeURIComponent(c.goal) +
      '&major=' + encodeURIComponent(c.major) +
      '&subjects=' + encodeURIComponent(JSON.stringify(c.subjects || [])) +
      '&hints=' + encodeURIComponent(c.hints || '') +
      '&manual=0';
    api(q, {}, 'GET').then(function (j) {
      setOptions((j.data && j.data.options) || [], (j.data && j.data.context) || null);
      done && done(true);
    }).catch(function () {
      setOptions([], c);
      done && done(false);
    });
  }

  // ---------------------------------------------------------- server id sync
  function ensureServerIds(done) {
    var db = dbNow(); var plan = activePlan(db);
    if (!db || !plan) { done && done(false); return; }
    var path = plan.server_id
      ? '/ai/plan/table?plan_id=' + encodeURIComponent(plan.server_id)
      : '/ai/plan/table';
    api(path, {}, 'GET').then(function (j) {
      if (!plan.server_id && j.data && j.data.plan_id) plan.server_id = j.data.plan_id;
      var rows = (j.data && j.data.tasks) || [];
      var local = tasksOf(db, plan.id);
      rows.forEach(function (serverTask) {
        var hit = local.filter(function (t) {
          return t.server_task_id && String(t.server_task_id) === String(serverTask.id);
        })[0];
        if (!hit) {
          hit = local.filter(function (t) {
            return !t.server_task_id &&
              normTitle(t.title) === normTitle(serverTask.title) &&
              date10(t.due_date) === date10(serverTask.date);
          })[0];
        }
        if (hit) hit.server_task_id = serverTask.id;
      });
      if (LP() && LP().save) LP().save();
      done && done(true);
    }).catch(function () { done && done(false); });
  }

  // ---------------------------------------------------------- rollover modal
  function showRolloverPrompt(overdue, plan) {
    if (state.asked || $('apt-roll-mask')) return;
    state.asked = true;
    buildStyle();
    var mask = document.createElement('div');
    mask.id = 'apt-roll-mask'; mask.className = 'apt-mask';
    mask.innerHTML = '<div class="apt-card small">' +
      '<div class="apt-hd"><h2>有 ' + overdue.length + ' 条之前没完成的任务</h2>' +
      '<p>新的一天到了，今日任务已按计划表推进到 ' + today(0) + '。' +
      '这些没做完的任务还留在原来的日期，你想怎么处理？</p></div>' +
      '<div class="apt-body">' +
      '<div class="apt-hint">学习任务可以自行勾选完成，也可以点右下角「📅 AI 计划表」' +
      '从课程 / 板块里挑选今天或接下来想学的内容；选好会直接跳到对应课程。' +
      '没完成的也可以让 AI 重新分配到剩余计划里，任务内容和已完成记录都不会丢。</div>' +
      '<div class="apt-choice">' +
      '<div class="apt-opt" data-strategy="today"><b>顺延到今天</b>' +
      '<span>把这 ' + overdue.length + ' 条搬到今天，和今天的任务一起做。</span></div>' +
      '<div class="apt-opt" data-strategy="redistribute"><b>重新分配到剩余计划</b>' +
      '<span>按考试日期前的剩余天数均分，避免某一天突然变太满。</span></div>' +
      '<div class="apt-opt" data-strategy="keep"><b>保持原样</b>' +
      '<span>不动旧任务，只推进到今天的新任务；之后仍可在计划表里换内容。</span></div>' +
      '</div></div>' +
      '<div class="apt-foot"><button class="apt-btn ghost" data-strategy="keep">先不处理</button></div>' +
      '</div>';
    document.body.appendChild(mask);
    var opts = mask.querySelectorAll('.apt-opt,.apt-foot [data-strategy]');
    for (var i = 0; i < opts.length; i++) {
      opts[i].onclick = (function (strategy) {
        return function () { applyRollover(strategy, overdue, plan); mask.remove(); };
      })(opts[i].getAttribute('data-strategy'));
    }
  }

  function applyRollover(strategy, overdue, plan) {
    var db = dbNow();
    if (db) {
      var ids = overdue.map(function (t) { return t.id; });
      var daysLeft = 7;
      if (plan && plan.end_date) {
        var diff = Math.round((new Date(date10(plan.end_date)) - new Date(today(0))) / 86400000);
        // 按考试日前剩余天数均分，不再只均摊 14 天。
        daysLeft = Math.max(1, Math.min(400, diff + 1));
      }
      (db.tasks || []).forEach(function (t) {
        if (ids.indexOf(t.id) < 0 || isDone(t)) return;
        if (strategy === 'today') t.due_date = today(0) + 'T00:00:00.000Z';
        else if (strategy === 'redistribute') {
          var i = ids.indexOf(t.id);
          var d = new Date(); d.setDate(d.getDate() + (i % daysLeft));
          t.due_date = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') +
            '-' + String(d.getDate()).padStart(2, '0') + 'T00:00:00.000Z';
        }
      });
      if (LP() && LP().save) LP().save();
    }
    var serverIds = overdue.map(function (t) { return t.server_task_id; })
      .filter(function (x) { return !!x; });
    if (serverIds.length && plan && plan.server_id) {
      api('/ai/plan/rollover', {
        plan_id: plan.server_id, task_ids: serverIds, strategy: strategy
      }).catch(function () {});
    }
    toast(strategy === 'today' ? '已顺延到今天' :
      strategy === 'redistribute' ? '已按剩余计划重新分配' : '已保持原计划不变');
    setTimeout(function () { location.reload(); }, 700);
  }

  function dailyCheck() {
    var db = dbNow(); var plan = activePlan(db);
    if (!db || !plan) return;
    var st = readState();
    if (st.date === today(0) && st.plan_id === plan.id) return;
    var overdue = tasksOf(db, plan.id).filter(function (t) {
      var d = date10(t.due_date);
      return !isDone(t) && d && d < today(0);
    });
    st.date = today(0); st.plan_id = plan.id; st.overdue = overdue.length;
    writeState(st);
    if (!overdue.length) return;
    ensureServerIds(function () { showRolloverPrompt(overdue, plan); });
  }

  // -------------------------------------------------------------- plan table
  // 日期不再用「未来 60 天」下拉：考试可能在一年后，下拉装不下。
  // 每行改成原生 date 输入，范围 = 计划开始日 → 考试日，选哪天都行。
  function buildDateRange(plan) {
    var end = date10(plan && plan.end_date) || today(60);
    if (end < today(0)) end = today(60);
    state.dateMax = end;
    state.dateMin = date10(plan && plan.start_date) || today(0);
  }

  function optionSelectHtml(currentLabel, keepKey) {
    var html = '<select class="apt-pick">';
    if (keepKey) {
      html += '<optgroup label="保持当前安排">' +
        '<option value="' + esc(keepKey) + '" selected>' + esc(currentLabel) +
        '（不改，保留原跳转）</option></optgroup>';
    } else {
      html += '<option value="" selected disabled>请选择要学的内容</option>';
    }
    state.groups.forEach(function (g) {
      html += '<optgroup label="' + esc(g) + '">';
      state.options.forEach(function (o) {
        if (o.group !== g) return;
        html += '<option value="' + esc(o.key) + '">' + esc(o.title) +
          ' · ' + esc(o.resource_label) + '</option>';
      });
      html += '</optgroup>';
    });
    return html + '</select>';
  }

  function dateInputHtml(selected) {
    var d = selected || today(0);
    return '<input type="date" class="apt-date" data-last="' + esc(d) + '"' +
      ' min="' + esc(state.dateMin || today(0)) + '"' +
      ' max="' + esc(state.dateMax || today(365)) + '"' +
      ' value="' + esc(d) + '">';
  }

  function rowHtml(t, planId, defaultDate) {
    var isNew = !t || !t.id;
    var id = isNew ? 'new-' + Date.now() + '-' + Math.random().toString(36).slice(2, 7)
      : String(t.id);
    var parts = splitAmount(t && t.title);
    var keepKey = isNew ? '' : 'keep:' + id;
    var amount = parts.amount || (t && t.amount) || '';
    var url = (t && t.resource_url) || '';
    var done = isDone(t);
    return '<div class="apt-row' + (done ? ' done' : '') + '" data-id="' + esc(id) + '"' +
      ' data-server="' + esc((t && t.server_task_id) || '') + '"' +
      ' data-plan="' + esc(planId) + '"' +
      ' data-keep-amount="' + esc(amount) + '" data-keep-url="' + esc(url) + '"' +
      ' data-keep-title="' + esc((t && t.title) || '') + '">' +
      '<input type="checkbox" class="apt-done" ' + (done ? 'checked' : '') +
      ' title="勾选 = 标记完成；任务仍保留在计划里，不会删除。删除请点右侧「删除」">' +
      optionSelectHtml(isNew ? '请选择要学的内容' : (parts.title || '当前任务'), keepKey) +
      dateInputHtml(date10(t && t.due_date) || defaultDate || today(0)) +
      '<span class="apt-amount">' + (amount ? '建议量：' + esc(amount) : '选好内容后显示建议量') +
      (done ? '<span class="apt-done-tag">已完成 · 仍保留在计划里</span>' : '') +
      '<span class="apt-dest">' + (url ? '跳到 ' + esc(url) : '暂未配置跳转') + '</span></span>' +
      '<button type="button" class="apt-go" data-go="' + esc(url) + '"' +
      (url ? '' : ' disabled') + '>去学习 →</button>' +
      '<button type="button" class="apt-del" title="删除这条（会从计划里移除）">删除</button>' +
      '</div>';
  }

  function refreshRow(row) {
    var key = row.querySelector('.apt-pick').value;
    var opt = state.byKey[key];
    var url, amount, dest;
    if (opt) {
      url = opt.resource_url;
      amount = opt.amount;
      dest = '跳到 ' + url + ' · ' + opt.resource_label;
    } else {
      url = row.getAttribute('data-keep-url') || '';
      amount = row.getAttribute('data-keep-amount') || '';
      dest = url ? ('跳到 ' + url + ' · 保持原任务') : '暂未配置跳转';
    }
    row.querySelector('.apt-amount').innerHTML =
      (amount ? '建议量：' + esc(amount) : '选好内容后显示建议量') +
      '<span class="apt-dest">' + esc(dest) + '</span>';
    var go = row.querySelector('.apt-go');
    go.setAttribute('data-go', url);
    go.disabled = !url;
  }

  // ------------------------------------------- 同一天不重复：选项置灰 + 冲突拦截
  function allRows() {
    return [].slice.call(document.querySelectorAll('#apt-body .apt-row'));
  }
  function rowKey(row) {
    var v = row.querySelector('.apt-pick').value;
    return v && v.indexOf('keep:') !== 0 ? v : '';
  }
  function rowDate(row) {
    return row.querySelector('.apt-date').value || today(0);
  }
  function syncPickAvailability() {
    var rows = allRows(), used = {};
    rows.forEach(function (row) {
      var k = rowKey(row);
      if (!k) return;
      var d = rowDate(row);
      (used[d] = used[d] || {})[k] = true;
    });
    rows.forEach(function (row) {
      var sel = row.querySelector('.apt-pick');
      var map = used[rowDate(row)] || {}, own = rowKey(row);
      for (var i = 0; i < sel.options.length; i++) {
        var op = sel.options[i];
        var base = op.getAttribute('data-base');
        if (base === null) {
          base = op.textContent;
          op.setAttribute('data-base', base);
        }
        var blocked = !!op.value && op.value.indexOf('keep:') !== 0 &&
          op.value !== own && !!map[op.value];
        op.disabled = !!blocked;
        op.textContent = base + (blocked ? '（当天已安排）' : '');
        op.title = blocked ? '这一天已经安排了这项内容，换一天或改选别的内容' : '';
      }
    });
  }
  function dateConflicts(row, newDate) {
    var k = rowKey(row);
    if (!k) return false;
    return allRows().some(function (other) {
      return other !== row && rowDate(other) === newDate && rowKey(other) === k;
    });
  }

  // ------------------------------------------------------------ 打开计划表
  function openPlanTable() {
    var db = dbNow();
    repairLocalDuplicates(false);
    var plan = activePlan(db);
    if (!db || !plan) { toast('还没有 AI 学习计划，请先在学习计划页定制一份'); return; }
    buildStyle();
    loadOptions(function () { renderPlanTable(plan); });
  }

  function renderPlanTable(plan) {
    var db = dbNow();
    state.planId = plan.id; state.serverPlanId = plan.server_id || null; state.deleted = [];
    var tasks = tasksOf(db, plan.id).slice().sort(function (a, b) {
      return String(date10(a.due_date)).localeCompare(String(date10(b.due_date))) ||
        (parseInt(a.id, 10) || 0) - (parseInt(b.id, 10) || 0);
    });
    buildDateRange(plan);
    var groups = {};
    tasks.forEach(function (t) {
      var d = date10(t.due_date) || '待定';
      (groups[d] = groups[d] || []).push(t);
    });
    var keys = Object.keys(groups).sort();
    var daysHtml = keys.map(function (d) {
      var list = groups[d];
      var tag = d === today(0) ? '<span class="apt-today-tag">今天</span>' : '';
      var isReal = d !== '待定';
      var add = isReal
        ? '<button type="button" class="apt-day-add" data-date="' + esc(d) +
          '" title="在这一天里新增一条任务，不会新建一天">＋ 在本日新增</button>' : '';
      return '<div class="apt-day" data-date="' + esc(d) + '"><div class="apt-day-hd"><b>' +
        esc(d) + '</b>' + tag +
        '<span>' + list.length + ' 条任务 · 换内容 / 换日期 / 勾选完成</span>' + add + '</div>' +
        list.map(function (t) { return rowHtml(t, plan.id); }).join('') + '</div>';
    }).join('');
    var hasSnapshot = false;
    try { hasSnapshot = !!localStorage.getItem(KEY_SNAPSHOT); } catch (e) {}

    var ctx = state.context || contextOf();
    var ctxText = (ctx && ctx.label) || goalLabel(ctx);
    var ctxSource = (ctx && ctx.source) ? '（来源：' + esc(ctx.source) + '）' : '';

    var mask = document.createElement('div');
    mask.id = 'apt-mask'; mask.className = 'apt-mask';
    mask.innerHTML = '<div class="apt-card" id="apt-card">' +
      '<div class="apt-hd"><h2>📅 AI 计划表 · ' + esc(plan.title || '我的学习计划') + '</h2>' +
      '<p>不用打字：从当前目标的课程 / 章节 / 知识点里挑「想学什么」，系统会带出建议量并直接跳到对应课程。' +
      '同一天里每项内容只能安排一次，已安排过的会置灰；想天天学就换一个日期。</p>' +
      '<div class="apt-ctx"><span>当前目标：<b>' + esc(ctxText) + '</b>' + ctxSource + '</span>' +
      '<button type="button" class="apt-btn ghost" id="apt-retarget">重新选择目标</button>' +
      '<span class="apt-ctx-tip">目录只显示这个专业要考的科目（医学不会出现数学）</span>' +
      '</div></div>' +
      '<div class="apt-body" id="apt-body">' +
      '<div class="apt-hint"><b>勾选 = 标记完成</b>：勾上后任务仍保留在计划里，不会删除；' +
      '要移除请点每行右侧「删除」。每一天右上角都有「＋ 在本日新增」，只在这一天里加任务，' +
      '不会另建一天。未完成的可以顺延到今天，或让 AI 重新分配到剩余计划里。</div>' +
      (daysHtml || '<div class="apt-hint">这个计划还没有任务，点某一天右上角的「＋ 在本日新增」。</div>') +
      '</div>' +
      '<div class="apt-foot">' +
      '<button type="button" class="apt-btn ghost" id="apt-dedupe">🧹 合并重复</button>' +
      (hasSnapshot ? '<button type="button" class="apt-btn danger" id="apt-restore">恢复 AI 原版</button>' : '') +
      '<button type="button" class="apt-btn ghost" id="apt-close">关闭</button>' +
      '<button type="button" class="apt-btn primary" id="apt-save">保存调整</button>' +
      '</div></div>';
    document.body.appendChild(mask);
    state.open = true;
    state.lastPlan = plan;
    syncPickAvailability();

    var retarget = $('apt-retarget');
    if (retarget) retarget.onclick = function () {
      mask.remove(); state.open = false;
      if (window.AIPlanWizard && window.AIPlanWizard.open) {
        toast('在向导里重新选目标 / 专业 / 科目，生成后加入即可');
        window.AIPlanWizard.open();
      } else {
        toast('请到「学习计划」页点「AI 定制计划」重新选择目标');
      }
    };

    $('apt-close').onclick = function () { mask.remove(); state.open = false; };
    mask.onclick = function (e) {
      if (e.target === mask) { mask.remove(); state.open = false; }
    };
    function addRowToDay(btn) {
      var day = btn.closest('.apt-day');
      var date = btn.getAttribute('data-date') || today(0);
      if (!day) return;
      var holder = document.createElement('div');
      holder.innerHTML = rowHtml({ id: '', title: '', due_date: date + 'T00:00:00.000Z',
        status: 'pending' }, plan.id, date);
      var row = holder.firstElementChild;
      day.appendChild(row);
      syncPickAvailability();
      var sel = row.querySelector('.apt-pick');
      if (sel) sel.focus();
      if (row.scrollIntoView) row.scrollIntoView({ block: 'nearest' });
    }
    $('apt-dedupe').onclick = function () {
      var n = repairLocalDuplicates(false);
      var payload = {};
      if (plan.server_id) payload.plan_id = plan.server_id;
      api('/ai/plan/dedupe', payload).catch(function () {});
      toast(n ? ('已合并 ' + n + ' 条重复任务') : '没有发现重复任务');
      mask.remove(); state.open = false;
      setTimeout(function () { location.reload(); }, 650);
    };
    var body = $('apt-body');
    body.onchange = function (e) {
      var cls = e.target.classList;
      if (!cls) return;
      if (cls.contains('apt-done')) {
        var doneRow = e.target.closest('.apt-row');
        if (doneRow) doneRow.classList.toggle('done', e.target.checked);
      } else if (cls.contains('apt-pick')) {
        var row = e.target.closest('.apt-row');
        if (row) refreshRow(row);
        syncPickAvailability();
      } else if (cls.contains('apt-date')) {
        var r = e.target.closest('.apt-row');
        var old = e.target.getAttribute('data-last') || today(0);
        if (r && dateConflicts(r, e.target.value)) {
          e.target.value = old;
          var label = (state.byKey[rowKey(r)] || {}).title || '这项内容';
          toast('这一天已经安排了「' + label + '」，请换一天或改选别的内容');
        } else {
          e.target.setAttribute('data-last', e.target.value);
        }
        syncPickAvailability();
      }
    };
    body.onclick = function (e) {
      var add = e.target.closest ? e.target.closest('.apt-day-add') : null;
      if (add) {
        e.preventDefault();
        addRowToDay(add);
        return;
      }
      var go = e.target.getAttribute && e.target.getAttribute('data-go');
      if (go && e.target.classList.contains('apt-go')) {
        e.preventDefault(); goStudy(go); return;
      }
      if (e.target.classList && e.target.classList.contains('apt-del')) {
        var row = e.target.closest('.apt-row');
        if (!row) return;
        var id = row.getAttribute('data-id');
        if (id && id.charAt(0) !== 'n') {
          var serverId = row.getAttribute('data-server');
          if (serverId) state.deleted.push(parseInt(serverId, 10));
        }
        row.parentNode.removeChild(row);
        syncPickAvailability();
      }
    };
    $('apt-save').onclick = function () { savePlanTable(mask, plan); };
    if ($('apt-restore')) $('apt-restore').onclick = function () { restoreSnapshot(plan); };
    ensureServerIds(function () {});
  }

  function findLocalTask(id) {
    var db = dbNow();
    if (!db || !id || String(id).charAt(0) === 'n') return null;
    return (db.tasks || []).filter(function (t) {
      return String(t.id) === String(id);
    })[0] || null;
  }

  function collectRows() {
    var rows = document.querySelectorAll('#apt-body .apt-row');
    var out = [];
    for (var i = 0; i < rows.length; i++) {
      var row = rows[i];
      var localId = row.getAttribute('data-id');
      var serverId = row.getAttribute('data-server');
      var localTask = findLocalTask(localId);
      if (!serverId && localTask && localTask.server_task_id) serverId = localTask.server_task_id;
      var picked = row.querySelector('.apt-pick').value;
      var opt = state.byKey[picked];
      var keep = !opt;
      out.push({
        local_id: localId, server_id: serverId ? parseInt(serverId, 10) : null,
        option_key: keep ? (serverId ? 'keep:' + serverId : null) : picked,
        keep_local: keep && !serverId,
        opt: opt || null,
        date: row.querySelector('.apt-date').value || today(0),
        status: row.querySelector('.apt-done').checked ? 'completed' : 'pending'
      });
    }
    return out;
  }

  // 保存兜底：同一天相同内容只留一条，且把服务端任务 id 保留在赢家身上
  function dedupeRows(rows) {
    var out = [], seen = {}, merged = 0;
    rows.forEach(function (r) {
      var original = findLocalTask(r.local_id);
      var label = r.opt ? ('opt:' + r.opt.key)
        : ('keep:' + normTitle(original && original.title));
      var key = label + '|' + r.date;
      if (!Object.prototype.hasOwnProperty.call(seen, key)) {
        seen[key] = out.length; out.push(r); return;
      }
      var idx = seen[key], prev = out[idx];
      merged++;
      var winner, loser;
      if (r.status === 'completed' && prev.status !== 'completed') {
        winner = r; loser = prev; out[idx] = r;
      } else {
        winner = prev; loser = r;
      }
      if (!winner.server_id && loser.server_id) winner.server_id = loser.server_id;
      else if (loser.server_id && loser.server_id !== winner.server_id) {
        state.deleted.push(loser.server_id);
      }
    });
    return { rows: out, merged: merged };
  }

  function savePlanTable(mask, plan) {
    var result = dedupeRows(collectRows());
    var rows = result.rows, merged = result.merged;
    var bad = rows.filter(function (r) {
      return r.local_id.charAt(0) === 'n' && !r.opt;
    });
    if (bad.length) { toast('新增的任务还没选内容，请从课程 / 板块里挑一条'); return; }

    var db = dbNow();
    if (db) {
      // 先把本计划原任务整体缓存下来（「保持当前安排」的行需要原标题与跳转地址），
      // 再从库里清空本计划的任务，最后按行【只写一次】——旧版这里保留旧对象又 push
      // 一份，导致每保存一次任务翻倍，是截图里同名任务成堆的根因。
      var originalMap = {};
      tasksOf(db, plan.id).forEach(function (t) { originalMap[String(t.id)] = t; });
      db.tasks = (db.tasks || []).filter(function (t) { return t.plan_id !== plan.id; });
      var maxId = (db.tasks || []).reduce(function (m, x) {
        return Math.max(m, parseInt(x.id, 10) || 0);
      }, 0);
      rows.forEach(function (r) {
        var parsed = parseInt(r.local_id, 10);
        var isNew = r.local_id.charAt(0) === 'n' || isNaN(parsed);
        var localId = isNew ? ++maxId : parsed;
        var original = isNew ? null : (originalMap[String(r.local_id)] || null);
        var o = r.opt;
        db.tasks.push({
          id: localId, plan_id: plan.id,
          server_task_id: r.server_id || (original && original.server_task_id) || null,
          title: o ? (o.title + '（' + o.amount + '）') : ((original && original.title) || '学习任务'),
          description: o ? ('板块：' + o.phase + ' › ' + o.subtopic)
            : ((original && original.description) || null),
          resource_url: o ? o.resource_url : ((original && original.resource_url) || null),
          course_id: o ? o.course_id : ((original && original.course_id) || null),
          due_date: r.date + 'T00:00:00.000Z',
          status: r.status,
          created_at: (original && original.created_at) || new Date().toISOString()
        });
      });
      if (LP() && LP().save) LP().save();
    }

    var serverTasks = rows.filter(function (r) { return !r.keep_local; }).map(function (r) {
      return { id: r.server_id || null, option_key: r.option_key,
               date: r.date, status: r.status };
    });
    var serverDeleted = state.deleted.filter(function (x) { return !!x && !isNaN(x); });
    var btn = $('apt-save'); if (btn) btn.disabled = true;
    if (plan.server_id) {
      api('/ai/plan/table', {
        plan_id: plan.server_id, tasks: serverTasks, deleted_ids: serverDeleted
      }).then(function () { finishSave(mask, true, merged); })
        .catch(function () { finishSave(mask, false, merged); });
    } else {
      finishSave(mask, false, merged);
    }
  }

  function finishSave(mask, serverOk, merged) {
    mask.remove(); state.open = false; state.deleted = [];
    var extra = merged ? '，已合并 ' + merged + ' 条重复任务' : '';
    toast(serverOk ? ('已保存，选好的内容会直接跳到对应课程' + extra) :
      ('本地计划表已保存；AI 服务未连上，数据库同步稍后可重试' + extra));
    setTimeout(function () { location.reload(); }, 650);
  }

  function restoreSnapshot(plan) {
    var raw = null;
    try { raw = JSON.parse(localStorage.getItem(KEY_SNAPSHOT) || 'null'); } catch (e) {}
    if (!raw || !raw.tasks) { toast('没有找到 AI 原版快照'); return; }
    if (!window.confirm('确定恢复 AI 原版计划吗？你在计划表里的调整会被覆盖。')) return;
    var db = dbNow();
    var currentServerIds = [];
    if (db) {
      currentServerIds = tasksOf(db, plan.id).map(function (t) { return t.server_task_id; })
        .filter(function (x) { return !!x; });
      db.tasks = (db.tasks || []).filter(function (t) { return t.plan_id !== plan.id; });
      var maxId = (db.tasks || []).reduce(function (m, x) {
        return Math.max(m, parseInt(x.id, 10) || 0);
      }, 0);
      // 快照里的 plan_id / id 可能属于已被清除的旧计划：统一改成当前计划并重新编号，
      // 否则恢复出来的任务会挂在已删除的计划下，首页看不到却又占着重复数据。
      raw.tasks.forEach(function (t) {
        var row = JSON.parse(JSON.stringify(t));
        row.id = ++maxId;
        row.plan_id = plan.id;
        db.tasks.push(row);
      });
      if (LP() && LP().save) LP().save();
    }
    if (plan.server_id) {
      var serverTasks = raw.tasks.map(function (t) {
        return {
          id: t.server_task_id || null, title: t.title, description: t.description,
          resource_url: t.resource_url, due_date: t.due_date, status: t.status || 'pending'
        };
      });
      var keep = serverTasks.map(function (t) { return String(t.id); });
      var removed = currentServerIds.filter(function (id) {
        return keep.indexOf(String(id)) < 0;
      });
      api('/ai/plan/table', {
        plan_id: plan.server_id, tasks: serverTasks, deleted_ids: removed
      }).catch(function () {});
    }
    var mask = $('apt-mask'); if (mask) mask.remove();
    state.open = false;
    toast('已恢复 AI 原版计划');
    setTimeout(function () { location.reload(); }, 650);
  }

  // ------------------------------------------------------------------ 入口
  function ensureEntry() {
    if ($('apt-entry')) return;
    var b = document.createElement('button');
    b.id = 'apt-entry'; b.className = 'apt-entry'; b.type = 'button';
    b.textContent = '📅 AI 计划表';
    b.onclick = function () { openPlanTable(); };
    document.body.appendChild(b);
  }

  function ensureHomeHint() {
    var first = document.querySelector('.today-item');
    if (!first) return;
    var host = first.parentNode;
    if (!host || host.querySelector('.apt-home-hint')) return;
    var note = document.createElement('div');
    note.className = 'apt-home-hint';
    note.innerHTML = '每日任务按日期自动推进 · 勾选 = 标记完成，任务仍保留在计划里（不会删除） · ' +
      '未完成的可顺延到今天，或让 AI 重新分配到剩余计划里 · ' +
      '点右下角「📅 AI 计划表」可每一天单独新增任务、换内容 / 换日期。';
    host.insertBefore(note, first);
  }

  var checked = false;
  function tick() {
    try {
      buildStyle();
      if (!checked) {
        checked = true;
        startupRepair();
        setTimeout(dailyCheck, 1600);
      }
      ensureEntry();
      ensureHomeHint();
    } catch (e) { /* 注入失败不影响原页面 */ }
  }
  window.addEventListener('hashchange', function () { setTimeout(tick, 400); });
  window.addEventListener('popstate', function () { setTimeout(tick, 400); });
  setTimeout(tick, 1100);
  setInterval(tick, 900);

  window.AIPlanTable = {
    open: openPlanTable,
    check: dailyCheck,
    dedupe: function () { return repairLocalDuplicates(true); },
    reset: function () {
      ['apt-mask', 'apt-roll-mask', 'apt-entry', 'apt-style', 'apt-toast'].forEach(function (id) {
        var el = $(id); if (el) el.remove();
      });
      var hints = document.querySelectorAll('.apt-home-hint');
      for (var i = 0; i < hints.length; i++) hints[i].remove();
      checked = false; startupDone = false;
      state.asked = false; state.open = false;
    }
  };
})();
