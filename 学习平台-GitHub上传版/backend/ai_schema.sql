-- ===========================================================================
-- 学研课堂 · AI 学习助手专用表（SQLite 方言）
-- 适用工程：deploy/app/  FastAPI + SQLAlchemy + learning_platform.db
--
-- 重要：本脚本只 CREATE TABLE IF NOT EXISTS 新增表，
--       绝不 ALTER / DROP 现有 15 张业务表，后端同学可放心执行。
--       ai_service.py 启动时会自动执行同样语句，一般无需手动跑。
--
-- 现有业务表（只读，AI 从这里取真实数据）：
--   users, courses, course_materials, learning_progress,
--   study_plans, plan_tasks, ai_sessions, ai_messages, ...
-- 新增 AI 表（读写，AI 的结论与中间状态落这里）：
--   ai_quiz_record       测验/知识点掌握度（含作业批改回写）
--   ai_homework_grade    作业自动批改结果
--   ai_preference        用户偏好档位 + 拒绝原因（越用越准）
--   ai_plan_constraint   用户主观意愿（每日时长/考试日期/优先模块）
--   ai_plan_revision     调整建议版本与裁决（pending / 三选一 / 过期）
--   ai_call_log          每次 AI 调用的 Prompt 版本、模型、耗时（可追溯）
--
-- 若后端换成 MySQL：把 AUTOINCREMENT 改 AUTO_INCREMENT，
--   TEXT 保持 TEXT，DATETIME 字符串改 DATETIME 类型即可。
-- ===========================================================================

CREATE TABLE IF NOT EXISTS ai_quiz_record (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  course_id INTEGER,
  kp_name TEXT NOT NULL,
  is_correct INTEGER NOT NULL,
  answered_at TEXT NOT NULL,
  source TEXT DEFAULT 'quiz'          -- quiz / homework_grade / seed / manual
);
CREATE INDEX IF NOT EXISTS ix_ai_quiz_user ON ai_quiz_record(user_id, answered_at);

CREATE TABLE IF NOT EXISTS ai_homework_grade (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  problem_id TEXT,
  language TEXT,
  code TEXT,
  score REAL,
  max_score REAL DEFAULT 100,
  dimensions_json TEXT,
  issues_json TEXT,
  suggestions_json TEXT,
  knowledge_points_json TEXT,
  summary TEXT,
  prompt_version TEXT,
  model TEXT,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_ai_grade_user ON ai_homework_grade(user_id, created_at);

CREATE TABLE IF NOT EXISTS ai_preference (
  user_id INTEGER PRIMARY KEY,
  answer_style TEXT DEFAULT 'auto',        -- auto / 详细拆解 / 简洁速答 / 深度拓展
  plan_mode TEXT DEFAULT '夯实基础',        -- 夯实基础 / 快速通关
  grading_focus TEXT DEFAULT '正确性优先',  -- 正确性优先 / 规范优先 / 效率优先
  feedback_depth TEXT DEFAULT '给分+提示',
  report_view TEXT DEFAULT '学生自查',      -- 学生自查 / 教师视角 / 简版
  daily_minutes_cap INTEGER,              -- 用户连续拒绝加量后变成硬上限
  avoid_new_tasks INTEGER DEFAULT 0,
  reject_reasons TEXT DEFAULT '[]',
  updated_at TEXT
);

CREATE TABLE IF NOT EXISTS ai_plan_constraint (
  user_id INTEGER PRIMARY KEY,
  plan_mode TEXT,
  daily_minutes INTEGER,
  exam_date TEXT,
  priority TEXT,
  updated_at TEXT
);

CREATE TABLE IF NOT EXISTS ai_plan_revision (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  plan_id INTEGER NOT NULL,
  trigger_type TEXT,                    -- 命中的规则，纯 SQL 判断
  stats_json TEXT,                      -- 那一刻的真实统计快照（可追溯）
  adjustments_json TEXT,                -- 带 evidence 的 diff 建议
  decision TEXT DEFAULT 'pending',     -- pending/accepted/rejected/partial/expired
  accepted_indexes TEXT,
  reject_reason TEXT,
  version_no INTEGER,
  new_plan_id INTEGER,                  -- 采纳后生成的新计划 id（旧计划 archived）
  expires_at TEXT,                      -- 3 天未处理自动过期，绝不自动生效
  created_at TEXT NOT NULL,
  decided_at TEXT
);

CREATE TABLE IF NOT EXISTS ai_call_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  module TEXT,                          -- chat/plan/adjustment/grading/report
  prompt_version TEXT,
  model TEXT,                           -- rule-based-fallback 或真实模型名
  latency_ms INTEGER,
  ok INTEGER,
  note TEXT,
  created_at TEXT NOT NULL
);

-- ===========================================================================
-- 答辩用：验证「数值真的从数据库算出来」的核对 SQL
-- 把 user_id 换成演示账号（默认 3 = student），与 AI 报告里的数字逐一对照
-- ===========================================================================
-- SELECT ROUND(SUM(last_position)/60.0,1) AS total_study_minutes,
--        ROUND(AVG(progress),2) AS avg_progress,
--        COUNT(DISTINCT substr(updated_at,1,10)) AS active_days
--   FROM learning_progress
--  WHERE user_id=3 AND substr(updated_at,1,10) BETWEEN '2026-11-18' AND '2026-11-24';
--
-- SELECT SUM(t.status='done')*1.0/COUNT(*) AS completion_rate
--   FROM plan_tasks t JOIN study_plans sp ON sp.id=t.plan_id WHERE sp.user_id=3;
--
-- SELECT kp_name, SUM(is_correct)*1.0/COUNT(*) AS accuracy, COUNT(*) AS attempts
--   FROM ai_quiz_record WHERE user_id=3 GROUP BY kp_name HAVING accuracy<0.5;
--
-- SELECT module, model, prompt_version, COUNT(*) FROM ai_call_log GROUP BY module, model, prompt_version;
