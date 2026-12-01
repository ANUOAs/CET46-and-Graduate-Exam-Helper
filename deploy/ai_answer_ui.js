/* ===========================================================================
 * 学研课堂 · AI 答案阅读排版（作业帮式）
 * ---------------------------------------------------------------------------
 * 由 build_ai_ui.py 内联进三个页面：
 *   deploy/ai_console.html                     —— AI 试验台
 *   deploy/web/index.html                      —— 完整平台（8000）
 *   桌面「学习平台-AI助手(双击打开).html」      —— 双击版网页
 *
 * 只负责「把纯文本答案渲染成分节卡片」，不碰任何业务数据。
 * 后端 render_chat_text() 已保证分节标题、空行、编号步骤；即使本脚本
 * 未加载，纯文本本身也不会再退化成一堵墙。
 * =========================================================================== */
(function () {
  'use strict';

  var HEADERS = {
    '答案': 1, '解析': 1, '核心知识点': 1, '易错提醒': 1,
    '知识点拓展': 1, '范围说明': 1, '关联章节': 1, '自测小题': 1
  };

  var CSS = [
    '.ai-rich{white-space:normal !important;line-height:1.95 !important;',
    'font-size:15.5px !important;padding:18px 22px !important;max-width:92% !important;',
    'background:#fff !important;border:1px solid #dbeafe !important;color:#1f2937 !important;',
    'box-shadow:0 2px 10px rgba(30,64,175,.06);}',
    '.ai-rich .ai-h{font-size:17px;font-weight:700;color:#1d4ed8;letter-spacing:1px;',
    'border-left:4px solid #3b82f6;padding-left:11px;margin:20px 0 11px;line-height:1.5;}',
    '.ai-rich .ai-h:first-child{margin-top:2px;}',
    '.ai-rich .ai-p{margin:0 0 9px;line-height:1.95;}',
    '.ai-rich .ai-indent{padding-left:12px;color:#374151;}',
    '.ai-rich .ai-step{display:flex;gap:11px;align-items:flex-start;margin:0 0 13px;',
    'padding:12px 14px;background:#f8fbff;border:1px solid #e5edff;border-radius:10px;}',
    '.ai-rich .ai-num{flex:none;width:25px;height:25px;line-height:25px;text-align:center;',
    'background:#3b82f6;color:#fff;border-radius:50%;font-size:13px;font-weight:700;}',
    '.ai-rich .ai-step-body{flex:1;min-width:0;}',
    '.ai-rich .ai-step-title{font-weight:700;color:#1e3a8a;margin-bottom:5px;}',
    '.ai-rich .ai-step-line{margin:0 0 4px;color:#374151;line-height:1.9;word-break:break-word;}',
    '.ai-rich .ai-li{position:relative;padding-left:17px;margin:0 0 8px;line-height:1.9;}',
    '.ai-rich .ai-li:before{content:"";position:absolute;left:2px;top:.78em;width:6px;height:6px;',
    'background:#3b82f6;border-radius:50%;}',
    '.ai-rich .ai-gap{height:9px;}',
    '.ai-rich .ai-rule{height:1px;background:repeating-linear-gradient(90deg,#d1d5db 0 6px,transparent 6px 12px);margin:16px 0 10px;}',
    '.ai-rich .ai-foot{font-size:12px;color:#6b7280;line-height:1.8;margin:0 0 3px;}',
    '.ai-rich .ai-warn{background:#fffbeb;border:1px solid #fde68a;color:#92400e;',
    'padding:9px 12px;border-radius:8px;margin:8px 0;font-size:13px;line-height:1.8;}',
    '.ai-ui-bar{position:fixed;right:16px;top:14px;z-index:99999;display:flex;gap:8px;',
    'align-items:center;font:13px/1.4 system-ui,"Microsoft YaHei",sans-serif;',
    'background:rgba(255,255,255,.96);border:1px solid #e5e7eb;border-radius:999px;',
    'padding:7px 13px;box-shadow:0 4px 16px rgba(0,0,0,.09);}',
    '.ai-ui-bar select{border:1px solid #d1d5db;border-radius:6px;padding:3px 6px;',
    'font:13px system-ui,"Microsoft YaHei",sans-serif;background:#fff;color:#374151;}',
    '.ai-ui-bar .dot{width:8px;height:8px;border-radius:50%;background:#9ca3af;display:inline-block;margin-right:5px;}',
    '.ai-ui-bar .dot.on{background:#16a34a;} .ai-ui-bar .dot.off{background:#dc2626;}',
    '.ai-ui-bar .st{color:#4b5563;font-size:12px;}'
  ].join('');

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  /* 把后端分节纯文本渲染成卡片式 HTML */
  function render(raw) {
    var text = String(raw == null ? '' : raw).replace(/\r/g, '');
    // 兼容旧版【标题】正文格式：先转成独立标题行
    text = text.replace(/【([^】]{1,14})】/g, '\n\n$1\n');
    var src = text.split('\n'), lines = [];
    for (var i = 0; i < src.length; i++) {
      var L = src[i];
      if (!L.trim()) { lines.push(''); continue; }
      // 超长行按句末标点拆成短行，保留阅读留白
      if (L.trim().length > 70) {
        var pieces = L.replace(/([。；！？])/g, '$1\n').split('\n');
        for (var k = 0; k < pieces.length; k++) {
          if (pieces[k].trim()) lines.push(pieces[k]);
        }
      } else {
        lines.push(L);
      }
    }

    var out = [], gap = false;
    function flush() { if (gap) { out.push('<div class="ai-gap"></div>'); gap = false; } }
    for (var j = 0; j < lines.length; j++) {
      var line = lines[j], t = line.trim();
      if (!t) { gap = true; continue; }
      if (HEADERS[t]) { flush(); out.push('<div class="ai-h">' + esc(t) + '</div>'); continue; }
      if (/^[─—═]{5,}$/.test(t)) { flush(); out.push('<div class="ai-rule"></div>'); continue; }
      if (/^依据（数据库聚合）|^答疑风格|^画像区间|^模型：|^AI 生成内容/.test(t) || /｜/.test(t)) {
        flush(); out.push('<div class="ai-foot">' + esc(t) + '</div>'); continue;
      }
      var st = t.match(/^(\d+)[\s、.．]+(.*)$/);
      if (st) {
        flush();
        var body = [];
        if (st[2]) body.push(st[2]);
        // 后续缩进行归入同一步，形成「一步一卡」
        while (j + 1 < lines.length) {
          var nxt = lines[j + 1], nt = nxt.trim();
          if (!nt) break;
          if (/^\s{2,}/.test(nxt) && !HEADERS[nt] && !/^\d+[\s、.．]/.test(nt) && !/^[·•]/.test(nt)) {
            body.push(nt); j++;
          } else { break; }
        }
        var inner = body.map(function (x, k) {
          return '<div class="' + (k === 0 ? 'ai-step-title' : 'ai-step-line') + '">' + esc(x) + '</div>';
        }).join('');
        out.push('<div class="ai-step"><span class="ai-num">' + esc(st[1]) +
                 '</span><div class="ai-step-body">' + inner + '</div></div>');
        continue;
      }
      var li = t.match(/^[·•]\s*(.*)$/);
      if (li) { flush(); out.push('<div class="ai-li">' + esc(li[1]) + '</div>'); continue; }
      flush();
      out.push('<p class="ai-p' + (/^\s{2,}/.test(line) ? ' ai-indent' : '') + '">' + esc(t) + '</p>');
    }
    return out.join('');
  }

  var seen = new WeakMap();
  var SELECTOR = '.msg.assistant .bubble, [data-ai-rich]';

  function enhance(el) {
    var raw = el.textContent || '';
    if (!raw || seen.get(el) === raw) return;
    seen.set(el, raw);
    // 只处理 AI 答案，用户消息/普通提示保持原样
    if (raw.indexOf('\n') < 0 || (!/答案/.test(raw) && !/解析/.test(raw))) return;
    el.innerHTML = render(raw);
    el.classList.add('ai-rich');
    seen.set(el, el.textContent || raw);
  }

  function enhanceAll() {
    var nodes = document.querySelectorAll(SELECTOR);
    for (var i = 0; i < nodes.length; i++) enhance(nodes[i]);
  }

  function start() {
    if (!document.getElementById('ai-answer-ui-css')) {
      var st = document.createElement('style');
      st.id = 'ai-answer-ui-css';
      st.textContent = CSS;
      document.head.appendChild(st);
    }
    enhanceAll();
    // Vue 每次重绘会把 bubble 的 textContent 重置，轮询兜住
    setInterval(enhanceAll, 300);
  }

  window.AIAnswerUI = { render: render, css: CSS, enhanceAll: enhanceAll, start: start };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
