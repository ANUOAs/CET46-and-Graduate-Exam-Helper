# 学研课堂 · AI 学习平台

一个带 AI 学习助手的在线学习平台（Vue 3 + FastAPI + SQLite / MySQL），包含智能答疑、学习路径推荐、作业自动批改、学习报告生成四个 AI 模块。

> 本仓库只放**源码与文档**。依赖、构建产物、本机数据库、密钥和可以一键打开的成品网页都不入库，按下面说明自己生成即可。

## 目录结构

| 目录 | 内容 |
| --- | --- |
| `backend/app/` | FastAPI 主后端：路由 `routers/`、数据模型 `models.py`、AI 内核 `services/ai_engine.py`、鉴权 `security.py` |
| `backend/ai_service.py` | 独立 AI 服务（只用 Python 标准库，端口 8001/8020），把 AI 能力以 HTTP 暴露给主后端 |
| `backend/ai_*.js` | 注入到前端页面的 AI 交互脚本（计划向导、计划表、答疑排版、批改、报告）；由 `build_ai_ui.py` 注入 |
| `backend/ai_schema.sql`、`seed_ai_data.py`、`ai_seed_csv/` | AI 专用表结构与演示数据，运行 `python seed_ai_data.py --reset --all` 重建 |
| `backend/course_catalog.json` | 网页真实课程目录，id 与前端 `#/course/:id` 一致，计划表选项目录由此生成 |
| `frontend/` | Vue 3 + Vite 前端源码（`src/views/` 是各个页面） |
| `docs/` | 设计方案、AI 模块接入说明、项目计划书 / 总结 / 职责说明 |
| `tools/` | 数据库查看与 MySQL 迁移小工具 |

## 本地跑起来

```bash
# 后端
cd backend
python -m venv .venv && .venv\Scripts\activate      # Windows
pip install -r requirements.txt
python seed_ai_data.py --reset --all                  # 生成演示数据库
python run.py                                        # http://127.0.0.1:8000/docs

# AI 服务（另开一个终端，无需额外装依赖）
cd backend
python ai_service.py                                 # http://127.0.0.1:8001

# 前端
cd frontend
npm install
npm run dev
```

## 配置（重要）

```bash
cd backend
copy .env.example .env            # 填本机数据库地址、SECRET_KEY、AI 服务地址
copy ai_llm.env.example ai_llm.env  # 填【你自己的】大模型 API Key
```

**`.env` 和 `ai_llm.env` 已在 `.gitignore` 中，绝对不要提交。** 仓库里只保留 `*.example` 模板。
不填 Key 也能跑：AI 会自动降级为规则兜底，所有数值仍来自真实数据库 SQL 聚合，只是文案不是模型写的。

## 设计约定

- 学习时长、完成率、薄弱点等**客观数值一律由 SQL 聚合**得到，AI 只生成建议，不改动数值。
- 用户先选「考试目标 → 专业 → 板块 → 每日时长 / 考试日期」，AI 生成计划**预览**，由用户决定采纳 / 部分采纳 / 保留原计划后才写库。
- 学习计划表只让用户从服务端目录里「选」，前端只传 `option_key`，跳转地址由服务端按真实课程 id 生成，不采信模型或用户手写的 URL。
- 页面右上角不放 AI 入口；AI 定制卡片只在用户首次进入「学习计划」时弹出。

## 依赖与产物不入库

`.venv/`、`node_modules/`、`dist/`、`web/assets/`、`*.db`、多个 1.8 MB 的单机版 HTML 成品、zip / exe 安装包都没有上传，也不需要上传——按上面的命令可以重新生成。演示数据库用 `seed_ai_data.py` 重建即可。
