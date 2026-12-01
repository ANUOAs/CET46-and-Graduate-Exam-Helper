# AI 学习助手模块 · 接入说明（对齐真实工程）

> 面向：负责 API 的模块负责人 + 后端同学
> 生成日期：2026-11-24　｜　适用工程：`教育平台/deploy/`（FastAPI + SQLAlchemy + SQLite）
> 后端 `.py` 源码**一行未动**（`call_ai()` 保持原样）；`deploy/.env` 仅补本地 AI 服务地址。
> 2026-11-24 追加：为让「打开网页就能用 AI」，另修了前端 1 行 URL 构造缺陷，并给已构建页面注入了答案排版脚本（详见第十三章）。

---

## 〇、先看这里：`call_ai` 在哪、网页怎么打开

### `call_ai` 的确切位置

| 项 | 位置 | 说明 |
|---|---|---|
| **定义** | `deploy/app/routers/ai.py` **第 23 行** `def call_ai(messages: list[dict]) -> str:` | 文件开头注释就写着「在 call_ai() 中预留对接点」 |
| **唯一调用点** | 同文件 **第 113 行** `answer = call_ai(messages)` | 位于 `POST /api/v1/ai/sessions/{session_id}/messages`，也就是前端「AI 助手」页发消息时 |
| **开关** | `deploy/app/config.py` 的 `AI_API_BASE_URL` / `AI_API_KEY` | 实际值来自 `deploy/.env` |
| **已填好的值** | `AI_API_BASE_URL=http://127.0.0.1:8020/ai/chat`、`AI_API_KEY=demo-token` | 指向本次新增的本地 AI 服务，**不是**大模型厂商地址 |

`call_ai()` 做的事：把最近 10 条历史消息 + 新问题打包成 `{"messages":[...]}`，POST 到 `AI_API_BASE_URL`，带 `Authorization: Bearer ${AI_API_KEY}`，取返回值的 `content` 或 `answer` 当回复文本，再由后端把 user / assistant 两条消息写进 `ai_messages` 表。**它本身不含任何 AI 逻辑，只负责转发**，所以 AI 能力全在 `deploy/ai_service.py` + `deploy/app/services/ai_engine.py` 里。

### 四种「打开网页」的方式，别搞混

| 想做什么 | 打开哪个 | 能试真 AI 吗 |
|---|---|---|
| **一打开网页就是平台首页（推荐，演示用这个）** | **双击桌面唯一成品 `学习平台-双击打开.html`**；要顺带自动起 AI 服务就双击 `学习平台-AI-双击打开.bat` | ✅ 自动登录 student、默认首页 `#/`；第一次点顶部「学习计划」弹 AI 定制向导，真 DeepSeek + 真实 SQLite |
| 直接进 AI 工具提问 | 双击上述桌面网页 → 点顶部「AI 助手」 | ✅ 真模型 + 作业帮式分节答案；服务没起时重试一次再回退演示回复 |
| 逐个调端点、核对落库 | 双击 `AI试验台-双击启动.bat` → `http://127.0.0.1:8020/?token=demo-token` | ✅ 五个模块全可点，不需要 npm / API Key |
| 在完整平台界面里试真实后端链路 | 双击 `完整平台+AI-双击启动.bat` → 自动开 `http://127.0.0.1:8000/?autologin=1#/` | ✅ 默认首页；走真实 `call_ai()` → AI 服务；会话与多轮消息落 `ai_sessions` / `ai_messages` |

> 早期版本会强制跳 `#/ai`，看起来跟旧版一样；**现已改成打开即首页**，见 13.7。
> 原始单文件 `学习平台-完整版(双击打开).html` 是 `__DEMO_ONLY__` 演示版（不含真 AI），
> 桌面被系统清理过，现在桌面放的是重新生成的成品，不是那个原文件。

桌面那个 bat 只做两件事：检测 8020 端口，没占就起一个 `ai_service.py`；然后打开已经接好真 AI 的网页副本。网页**默认停在首页**，点「AI 助手」直接提问即可，**不用登录、不用开试验台、不用改环境变量**；第一次点「学习计划」会弹 AI 定制向导，连接状态（`已连接真实 AI · deepseek-flash`）、模型与答疑风格都在弹窗里选，右上角只剩「AI 设置」小胶囊。服务没起时状态条变红并给出提示，AI 请求失败会自动回退成页面原来的演示回复，不会白屏。

工程根目录的两个 bat 会自动定位解压出来的 `.venv`（原 `pyvenv.cfg` 指向原作者机器 `C:\Users\PC\...`，已改成本机路径）。**不要双击原来的 `一键启动.bat`**：它找的是另一套目录结构，对这份解压目录不适用。

启动后：
- 试验台 `GET /` 返回 `deploy/ai_console.html`，五个标签页：智能答疑（多轮 + 三档风格）、学习计划闭环（意愿 → 生成 → 诊断 diff → 三选一裁决）、作业自动批改、周/月学习报告、偏好档位。
- 顶部徽章显示 `model = rule-based-fallback` 表示当前是**规则兜底**：所有数值、知识点名称、章节、课时都取自真实数据库，讲解正文用模板组织；填入 `AI_LLM_BASE_URL / AI_LLM_API_KEY / AI_LLM_MODEL` 后由大模型撰写正文，其余流程与落库完全不变。
- 想直接看接口：平台 `http://127.0.0.1:8000/docs`（Swagger），AI 服务 `http://127.0.0.1:8020/healthz`。
- 停止：关掉弹出的黑色 `AI-Service-8020` / `Backend-8000` 窗口即可，不占端口。

### 排错速查

| 现象 | 原因 / 处理 |
|---|---|
| 网页打不开 | 看黑色服务窗口的报错；确认 8020 未被占用；或设 `AI_SERVICE_PORT=9000` 并同步改 `.env` 与网页 URL |
| 平台页回复「AI 服务未配置」 | `.env` 没被读到：启动后端时工作目录必须是 `deploy/`（bat 已用 `/D` 保证） |
| 回复「AI 服务调用失败」 | AI 服务没起，或 `AI_API_KEY` 与 `AI_SERVICE_TOKEN` 不一致（两边都用 `demo-token`） |
| 试验台调用返回 401 | 网页地址少了 `?token=demo-token`；服务启用令牌时，页面 JS 会从 URL 参数读取并自动带上 |
| 登录不了 | 用 `student / student123`（种子账号，id=3，也是 AI 服务默认取数用户） |
| 端口都正常但数值很怪 | 演示数据由 `python seed_ai_data.py --all` 导入，可用 `--reset` 清空后重导 |

### DeepSeek 已接入（2026-11-24，双击 bat 即生效）

用户提供了 DeepSeek Key，已配置好，**不需要手动设环境变量**：

| 项 | 值 / 位置 |
|---|---|
| 配置文件 | `deploy/ai_llm.env` — **含密钥，勿提交仓库、勿发群、答辩截图请遮住** |
| 端点 | `https://api.deepseek.com/v1` |
| 模型 | `deepseek-flash`（完整业务 Prompt 约 10 秒）；可改 `deepseek-v4-pro`（讲解更细，约 33 秒） |
| 超时 | `AI_LLM_TIMEOUT=60`（客户端原固定 30 秒，会把长 Prompt 全拖成规则兜底） |
| 加载逻辑 | `ai_engine.load_local_llm_env()` 在 import 时读取该文件，环境变量优先；服务启动只打印文件名，不打印密钥 |

**为什么不放 `deploy/.env`**：后端 `config.py` 的 `Settings` 只声明了 `AI_API_BASE_URL / AI_API_KEY`，
pydantic-settings 对 `.env` 里未声明的额外字段会报错，写进去会导致后端起不来，因此单独一个文件。

实测：6 次模型调用全部 `真实模型返回`、0 次降级 —— 答疑 1324 字符（含真实正确率 0.33）、
计划 6 条任务、诊断 3 条带 evidence 的建议、批改 33 分 + 4 问题 + 4 建议、
周报 140 分钟 / 2 个薄弱点、平台页面答疑 1552 字符。

切真模型后补的 3 处（都在 `ai_engine.py`）：
1. **输出量限制**：计划 Prompt 限定 4~6 条任务、诊断限定 ≤3 条建议，并把写库硬上限收到 6 条 —— 计划生成从 50 秒降到约 3 秒；
2. **evidence 命名归一化**：模型爱写 `weak_points.accuracy`，统一取末段为 `accuracy`，数值仍严格与 SQL 结果比对，不放宽防幻觉；
3. **空建议兜底**：模型输出被校验全拦掉时，用同一份 SQL 统计重新生成规则建议，并在 `adjustments.source_note` 标注来源，保证诊断→裁决闭环始终可演示。

**答辩前恢复干净数据**（联调会生成大量计划，把完成率从 40% 拉到 4%）：

```bash
cd deploy
python seed_ai_data.py --reset     # 清 seed 数据 + AI 生成的计划/结论/会话/日志（只动 user_id=3）
python seed_ai_data.py --all       # 重新导入，回到 140 分钟 / 40% / 2 个薄弱点
```

> 用户同时给了一个 UUID 格式的字符串 `c1c2a71c-…`，在 `api.deepseek.com` 实测返回 401，
> 未启用、也未写入任何配置文件；若它是另一家平台的 Key，需同时提供对应 base_url 才能接入。

---

## 一、先纠正一个前提：后端和数据库其实都在

解压 `教育平台.zip` 后核对到的实际情况：

| 项 | 实际情况 | 位置 |
|---|---|---|
| 后端 | Python 3 + FastAPI + SQLAlchemy 2.x，路由前缀 `/api/v1`，统一响应 `{code,message,data}` | `deploy/app/` |
| 数据库 | **SQLite**，文件 `learning_platform.db`（262 KB），不是 MySQL | `deploy/learning_platform.db` |
| 连接串 | `DATABASE_URL=sqlite:///./learning_platform.db`，无账号密码（SQLite 是文件） | `deploy/.env` |
| 现有表 | **15 张业务表**：users / courses / course_materials / learning_progress / study_plans / plan_tasks / ai_sessions / ai_messages / questions / answers / comments / ratings / favorites / notifications / course_categories | 同库 |
| 种子数据 | 3 分类、1 门「大学英语四级·全程班」、5 份资料、3 个账号（admin / teacher / student） | 同库 |
| AI 对接点 | `routers/ai.py` 第 23 行 `call_ai()` **已经预留好了**：配置 `AI_API_BASE_URL` 就 POST `{"messages":[...]}`，取返回值 `content` 或 `answer` | `deploy/app/routers/ai.py` |
| 原未配置项 | 解压时 `.env` 里 `AI_API_BASE_URL=` / `AI_API_KEY=` 是空的，答疑只返回占位文案；**现在已填**为本地 AI 服务地址 `http://127.0.0.1:8020/ai/chat` | `deploy/.env` |

所以「后端仓库没搞好、数据库也没有」这一点，压缩包里的版本其实已经不成立。真正缺的是：**AI 生成逻辑、AI 结论落库的表、以及大模型 API**。这三样本次都补齐了，并且都留了可替换的位置。

> 老师《基于Python的AI实践问题.txt》第 1 条要求的答案可以直接写进文档：
> ① SQLite；② 文件型数据库，无账号密码，连接串 `sqlite:///./learning_platform.db`；
> ③ 15 张业务表 + 6 张 AI 专用表，字段与行数可用 `python seed_ai_data.py --verify` 打印核对。

---

## 二、【预留位】总览 —— 你要的「位置」在这里

代码里所有预留位都用 `【预留位 ①②③④】` 标注，搜索即可定位。

| 编号 | 预留什么 | 具体位置 | 谁填 | 不填会怎样 |
|---|---|---|---|---|
| ① | **真实大模型 API** | `app/services/ai_engine.py` → `LLMClient` / `OpenAICompatibleClient` / `get_llm_client()`；环境变量 `AI_LLM_BASE_URL` / `AI_LLM_API_KEY` / `AI_LLM_MODEL` | 你（API 负责人） | 自动走规则兜底，四个模块照常可用、数据照常落库，只是文案不是模型写的 |
| ② | **用户身份 user_id** | 后端 `app/routers/ai.py` 的 `call_ai()` | 后端同学（3 行 diff，见第五节） | 能跑通，但按默认账号 `AI_DEFAULT_USER_ID=3` 取数；响应 `_meta.identity_source` 会标注 `default(需后端补传 user_id)` |
| ③ | **数据源** | `ai_engine.py` → `Store`（默认直连真实 SQLite）/ `HttpStore`（空壳）| 以后换 MySQL 或改成调后端 HTTP 接口时 | 默认就是真实 `learning_platform.db`，无需改动 |
| ④ | **路由挂载** | `ai_engine.py` 六个 `run_*` 纯函数入口 | 后端同学（若不想单独起进程） | 用独立进程 `ai_service.py` 即可，零路由改动 |
| ⑤ | **服务令牌**（可选）| `AI_SERVICE_TOKEN`，与后端 `.env` 的 `AI_API_KEY` 保持一致 | 你 | 留空 = 不校验，方便本地开发 |

**核心设计**：AI 模块不依赖你的 API 形式。你把 Key 填进 ①，或者把 `run_*` 挂进自己的路由 ④，两种都行；不填也能完整演示。

---

## 三、新增文件清单（全部是新增，无覆盖）

| 文件 | 作用 |
|---|---|
| `deploy/ai_service.py` | 独立 AI 服务（标准库 HTTP，**零第三方依赖**）。`POST /ai/chat` 严格对齐现有 `call_ai()` 契约 |
| `deploy/app/services/ai_engine.py` | 内核：真实 SQL 聚合、统一画像、4+1 份 Prompt、evidence 校验、版本化裁决、LLM 可插拔、6 个 `run_*` 业务入口 |
| `deploy/ai_schema.sql` | 6 张 AI 专用表 DDL + 答辩用核对 SQL（**只 CREATE，不 ALTER 现有表**）|
| `deploy/seed_ai_data.py` | 生成 CSV 表格 → 批量导入真实数据库 → 验证表/行数/聚合结果 |
| `deploy/ai_seed_csv/*.csv` | 4 份演示数据表格（学习进度、测验记录、历史批改、自建计划任务）|
| `deploy/AI模块接入说明.md` | 本文件 |

---

## 四、三步接起来（最小改动，现有源码一行不动）

**第 1 步：填 `.env`（后端侧，字段本来就有）**

```ini
# deploy/.env
AI_API_BASE_URL=http://127.0.0.1:8020/ai/chat
AI_API_KEY=demo-token
```

**第 2 步：起 AI 服务**

```bash
cd deploy
AI_SERVICE_TOKEN=demo-token python ai_service.py      # 默认 127.0.0.1:8020
```

**第 3 步：正常启动后端**（原有 `python run.py` / `一键启动.bat` 不变）

此时现有 `AIAssistant.vue` **零改动**就能用：会话与多轮消息仍由你们后端 `ai_sessions` / `ai_messages` 落库，回复内容来自 AI 服务，且已经注入真实数据库画像与课程目录。

> 验证：不打 `user_id` 的 `call_ai()` 原样请求已实测能取到文本（297 字符），
> `_meta.identity_source` 标为 `default(需后端补传 user_id)`。

---

## 五、后端要补的 3 行（【预留位 ②】，按人取数的关键）

现有 `call_ai()` **只传 messages，不带用户身份**，服务没法知道查谁的库。补这 3 行即可：

```diff
 # deploy/app/routers/ai.py
-def call_ai(messages: list[dict]) -> str:
+def call_ai(messages: list[dict], user_id: int | None = None) -> str:
     ...
-        payload = json.dumps({"messages": messages}).encode("utf-8")
+        payload = json.dumps({"messages": messages, "user_id": user_id}).encode("utf-8")

 # send_message() 内
-    answer = call_ai(messages)
+    answer = call_ai(messages, current.id)
```

服务侧 `pick_user()` 已支持从 `body.user_id` / `?user_id=` / `X-User-Id` 三处读取，随便选一种。
**不补也能跑**，只是所有用户共用默认账号的数据 —— 答辩时这会成为「个性化是不是假的」的漏洞，建议补上。

---

## 六、端点契约

`/ai/chat` 是**顶层** `content` / `answer`（为了对齐 `call_ai()`），其余端点统一 `{code:0,message,data}`。

| 方法 | 路径 | 请求体 / 参数 | 返回要点 | 对应指导书必做项 |
|---|---|---|---|---|
| POST | `/ai/chat` | `{messages:[{role,content}], user_id?, course_id?, style?}` | 顶层 `content`（纯文本，可直接进聊天框）+ `data`（结构化 answer / key_points / extensions / related_chapter）| 智能答疑 |
| POST | `/ai/plan/generate` | `{user_id, plan_mode, daily_minutes, exam_date, priority, course_id?}` | 生成 `study_plans(source='ai')` + `plan_tasks`，返回 `plan_id`/`tasks` | 学习路径推荐 |
| POST | `/ai/plan/diagnose` | `{user_id, plan_id?}` | `stats`（真实 SQL 聚合）+ `trigger_hits` + 带 `evidence` 的 diff 建议，落 `ai_plan_revision` 且 `decision=pending` | 学习路径推荐 |
| POST | `/ai/plan/decide` | `{user_id, revision_id, decision, accepted_indexes?, reject_reason?}` | 采纳/保留/部分采纳；采纳后复制计划生成新版本、旧版 `archived`、偏好回写 | 用户裁决闭环 |
| POST | `/ai/homework/grade` | `{user_id, problem_id, language, code, rubric, course_id?}` | 逐项评分 + issues + suggestions，落 `ai_homework_grade`，知识点掌握度回写 `ai_quiz_record` | 作业自动批改 |
| GET | `/ai/report?user_id=&period=week\|month` | — | 兼容现有前端的 `course_count/total_study_minutes/avg_progress/records` + 新增 `weak_points`/`overview`/`source_tables` | 学习报告生成 |
| GET/POST | `/ai/prefs?user_id=` | POST 传档位字段 | 答疑风格、计划模式、反馈侧重、每日上限… | 用户偏好层 |
| GET | `/ai/plan/revisions?user_id=` | — | 建议版本与裁决历史（可追溯）| — |
| GET | `/healthz`、`/ai/schema` | — | 表清单 / DDL / 模型与数据源信息（答辩展示用）| — |

**请求示例（答疑，等价于后端 `call_ai()`）**

```json
POST /ai/chat
{"messages":[{"role":"user","content":"四级听力主旨题总是错，怎么练？"}],"user_id":3}
```

```json
{"content":"...精准解答...\n【核心知识点】...\n— 答疑风格：详细拆解（auto）｜画像数据区间：2026-11-18~2026-11-24",
 "answer":"（同上）","code":0,"data":{...},"_meta":{"prompt_version":"ai-v1.0-20261124",
 "model":"rule-based-fallback","db":".../learning_platform.db",
 "identity_source":"request(按用户取数)","data_from_real_db":true}}
```

---

## 七、如果不想单独起进程（【预留位 ④】挂到你们自己的路由）

后端同学可直接把六个 `run_*` 挂进 `routers/ai.py`，前端统一走 `/api/v1`：

```python
# deploy/app/routers/ai.py 追加（示例，可直接复制）
from ..services import ai_engine as E

def _store():
    # 建议显式指定绝对路径，避免 uvicorn 工作目录差异
    return E.get_store(os.getenv("AI_DB_PATH"))

@router.post("/plan/generate", summary="AI 生成学习计划")
def ai_plan_generate(data: dict, current=Depends(get_current_user)):
    return ok(E.run_plan_generate(_store(), current.id, data))

@router.post("/homework/grade", summary="AI 作业批改")
def ai_grade(data: dict, current=Depends(get_current_user)):
    return ok(E.run_grade(_store(), current.id, data))
# run_diagnose / run_decide / run_report / run_prefs 同理
```

`E.get_store()` 默认连同一个 `learning_platform.db`；若后端换成 MySQL，把 `AI_DATA_SOURCE=http` 并实现 `HttpStore` 即可（【预留位 ③】），业务层一行不用改。

---

## 八、数据真实落库：新增 6 张表 + 批量导入

| 表 | 存什么 |
|---|---|
| `ai_quiz_record` | 测验 / 知识点掌握度（作业批改也会回写）|
| `ai_homework_grade` | 批改结果：分数、逐项维度、问题、建议、Prompt 版本、模型名 |
| `ai_preference` | 用户档位 + 拒绝原因（连续因「时间不够」拒绝 → 每日上限变硬约束）|
| `ai_plan_constraint` | 用户主观意愿：每日时长、考试日期、优先模块 |
| `ai_plan_revision` | 诊断快照、diff 建议、裁决结果、过期时间、新计划 id |
| `ai_call_log` | 每次调用的模块 / 模型 / Prompt 版本 / 耗时 / 降级原因 |

```bash
cd deploy
python seed_ai_data.py --all        # 生成 4 份 CSV → 批量导入 → 打印验证结果
python seed_ai_data.py --verify     # 只核对表、行数与 SQL 聚合
python seed_ai_data.py --reset      # 清除演示数据（需显式指定）
```

实测输出（导入后，直接查库）：

```
学习时长 = 140.0 分钟｜平均进度 = 39.86%｜活跃 7 天
任务完成率 = 40%（2/5）
薄弱点：等价无穷小替换/听力主旨题 33%（6 题）、虚拟语气/作文三段式 40%（5 题）
```

> 数据本身是模拟生成的（用于演示/测试），但**导入后就是数据库里的真实记录**，
> AI 的每一处数值都用 `ai_schema.sql` 末尾的核对 SQL 可以复算。
> 这正好回应老师第 6 条「表格批量导入数据库」和第 1 条「验证表里有什么内容」。

---

## 九、四个必做模块 ↔ 现有前端页面

| 指导书必做项 | 现状（压缩包版本）| 本次补齐 | 前端改动 |
|---|---|---|---|
| 智能答疑 | 会话/多轮已通，但 `call_ai()` 返回占位文案 | 注入真实画像 + 课程目录 + 知识点拓展 + 3 档风格 | **零改动即可用**；要切换风格加一个下拉，调 `POST /ai/prefs` |
| 学习路径推荐 | 「AI 生成」只是 `source` 标签，无生成接口 | 真实 SQL 聚合 → 自动生成 → 落 `study_plans`/`plan_tasks` | `StudyPlan.vue` 加「AI 生成计划」按钮 + diff 视图 + 三选一裁决 |
| 作业自动批改 | **完全没有**（唯一 0→1 缺口）| 评分/问题/建议 + 落库 + 知识点掌握度回写 | 新增上传题目与代码的页面/弹窗 |
| 学习报告 | 只有时长/进度，缺「薄弱点」 | 结构化 overview + 薄弱点（带数据依据）+ 趋势 + 建议 | `Report.vue` 加一块薄弱点列表即可（基础字段已兼容，零改动也能显示）|

前端 `api/index.js` 建议追加（若走 `/api/v1` 挂路由方案）：

```js
aiPlanGenerate: (data) => request('/ai/plan/generate', { method: 'POST', body: data, auth: true }),
aiDiagnose:     (data) => request('/ai/plan/diagnose', { method: 'POST', body: data, auth: true }),
aiDecide:       (data) => request('/ai/plan/decide',   { method: 'POST', body: data, auth: true }),
aiGrade:        (data) => request('/ai/homework/grade',{ method: 'POST', body: data, auth: true }),
aiPrefs:        (data) => request('/ai/prefs', { method: 'POST', body: data, auth: true }),
```

---

## 十、防造假的三道硬保障（答辩用）

1. **触发靠规则不靠模型**：`should_diagnose()` 用 SQL 结果判断（完成率 < 50%、日均 < 20 分钟、知识点正确率 < 50%、作业均分 < 60），LLM 不能自己觉得「你该调整了」。
2. **数值后端先算**：`build_stats()` 从 `learning_progress` / `plan_tasks` / `ai_quiz_record` / `ai_homework_grade` 聚合，原样塞进 Prompt 的 `【统计事实】`；Prompt 明令禁止修改、推算、补充任何数值。
3. **返回后再校验**：`validate_adjustments()` 要求每条建议的 `evidence.metric` 存在于真实指标集合且数值误差 ≤ 0.02，否则**丢弃该条**。实测：3 条输入（1 合法 + 1 编造指标 + 1 数值不符）→ 只保留 1 条。

`ai_call_log` 记录每次调用的 Prompt 版本、模型名、耗时与降级原因；模型不可用时自动降级到规则兜底并留痕（已实测 `WinError 10061 → 规则兜底可用`）。

---

## 十一、已完成的端到端验证（2026-11-24）

```
[1] healthz ok，22 张表，AI 表 6 张
[2] 智能答疑：content/answer 均存在，风格 auto→详细拆解，身份按请求 user_id=3
[3] 路径推荐：plan_id=3，3 条任务，source='ai'
[4] 诊断：3 条规则 → 3 条建议，每条挂 evidence（如 ai_quiz_record.accuracy=0.33）
[5] 裁决：partial 采纳 1 条 → 新计划 id=4，旧计划 archived，daily_minutes_cap 回写 30
[6] 作业批改：60 分，grade_id=3，落 ai_homework_grade
[7] 周报：140 分钟 / 1 门课 / 39.86% / 完成率 / 2 个薄弱点
[8] 偏好：avoid_new_tasks=1（拒绝原因回写生效）
[9] 落库：ai_call_log 5 行、ai_plan_revision 1 行、study_plans 4 行、plan_tasks 15 行
```

补充验证：现有 `call_ai()` 原样请求可对接 ✅｜evidence 防幻觉 ✅｜模型不可达自动降级 ✅
全部在**未配置大模型 Key** 的情况下完成，说明兜底链路完整。

---

## 十二、切真模型 / 后续待办

```bash
# 任何 OpenAI 兼容端点（含国产大模型）都能用，标准库实现，不用装 SDK
set AI_LLM_BASE_URL=https://your-endpoint/v1
set AI_LLM_API_KEY=sk-xxxx
set AI_LLM_MODEL=your-model
python ai_service.py
```

四份 Prompt（`build_qa_prompt` / `build_plan_prompt` / `build_grading_prompt` / `build_report_prompt`）可直接抄进《AI辅助开发提示词详细记录》，`PROMPT_VERSION` 会随每次调用落 `ai_call_log`。

仍需要人做的：① 申请并填入大模型 Key；② 补 `call_ai()` 的 3 行 user_id；③ 前端补 3 个按钮/页面；④ 若换 MySQL，实现 `HttpStore` 或改 `Store` 方言。这四项都不阻塞现在演示。

---

## 十三、答案可读性改造 + 真 AI 进入网页（2026-11-24 追加）

### 13.1 问题：原来是一堵墙

旧版 `render_chat_text()` 把模型返回的一大段 `answer` 和 `【核心知识点】【知识点拓展】【关联章节】`
用单个 `\n` 拼起来，模型又爱在一段里连写七八个 `【小标题】`，于是聊天框里就是密密麻麻一整块。
参照作业帮「答案 / 解析」的分节方式，改为**结构化输出 → 分节排版 → 网页富文本卡片**三层。

### 13.2 三层改造（都在本次交付里）

| 层 | 文件 | 做什么 |
|---|---|---|
| 输出契约 | `app/services/ai_engine.py` `build_qa_prompt` | 答疑 JSON 改为 `answer / steps[{title,content}] / key_points / common_mistakes / extensions / related_chapter / scope_note`；Prompt 里写死「禁用【】、Markdown 记号，单段不超过 2 句，一步一事、公式单独一行」 |
| 纯文本排版 | 同文件 `normalize_chat()` + `render_chat_text()` + `_short_lines()` | 兼容模型偶尔返回旧 Schema（按 `【】` 自动拆步）；输出 `答案 → 空行 → 解析（编号步骤）→ 核心知识点 / 易错提醒 / 知识点拓展（每行一条）→ 依据与免责`，超长句按句号拆短行。**即使不加载任何前端脚本也不会退回成一堵墙** |
| 网页富文本 | `deploy/ai_answer_ui.js` + `build_ai_ui.py` | 把上述分节渲染成卡片：蓝色分节标题、编号圆形步骤块、`·` 要点、虚线分隔、灰色数据依据脚注；行高 1.95、字号 15.5px、留白与作业帮答案页一致 |

`_fallback_chat()` 同步改成结构化输出，没配 Key 时同样是分节卡片，不再有「已记录你的问题」占位文案。
`ai_service.py` 的 `/ai/chat` 在渲染前把 `_meta.model` 注入结果，页脚会显示真实模型名。

### 13.3 真 AI 进入「我的网页」：四种入口

`build_ai_ui.py` 是幂等的注入器（重复运行不会叠加，靠 `WB_AI_UI_BEGIN/END` 标记），一条命令生成/更新三处：

```bash
cd deploy
python build_ai_ui.py
```

- `ai_console.html`：答案容器加 `data-ai-rich`，由共享脚本渲染。
- `web/index.html`：注入共享排版 + `?autologin=1` 自动登录（仅该参数下、且未登录时调用 `/api/v1/auth/login` 拿 student 令牌后 reload）。
- 源网页（桌面 `学习平台-完整版(双击打开).html`，被系统清理时自动改用 `deploy/_desktop_source_backup.html`）
  → **每次构建原地覆盖桌面唯一成品** `学习平台-双击打开.html`（不再生成别名副本），
  并在工程根目录同步留一份 `学习平台-AI助手(双击打开)-工程备份.html`，**不改用户原文件**；给成品注入：
  - `window.__REAL_AI_HOOK__`：AI 会话发消息时改走 `127.0.0.1:8020/ai/chat`（真实 SQLite 画像 + DeepSeek），带最近 10 条真实历史实现多轮；拿到真实回答后回写页面自带 localStorage 会话，刷新不丢；服务没起时重试一次再回退原演示回复。
  - `k8()` 请求入口加 4 行 await 接管；LPDB 暴露 `db()` / `save()` 供回写。
  - 自动登录 student、**默认首页 `#/`（不再强制跳 `#/ai`）**；首次进入 `#/plan` 弹 AI 定制向导，
    原右上角状态条与答疑风格下拉已收进该弹窗（见 13.6）。
  - 页面其余课程/计划/社区功能仍由它自带的本地数据库提供，行为不变。

桌面 `学习平台-AI-双击打开.bat` 负责「一键」：检测 8020 端口 → 没起就起 `ai_service.py` → 打开桌面成品（默认首页）。
它只用系统 `python`（AI 服务是纯标准库），路径用通配符定位，bat 内容全 ASCII 避免中文编码问题。

### 13.4 顺手修掉的一个真实缺陷（重要）

`frontend/src/api/index.js` 原文是 `const url = new URL(BASE + path)`，`BASE` 默认 `/api/v1`。
浏览器里 `new URL('/api/v1/auth/login')` 会直接抛 `Failed to construct 'URL': Invalid URL`——
也就是说**平台 8000 网页的所有接口原本都调不通**（演示模式因 `isDemo()` 提前短路才没暴露）。
已修源码为 `new URL(BASE + path, window.location.href)`，并由 `build_ai_ui.py` 给已构建的
`web/assets/index-*.js` 打等价补丁（2 处，幂等）。这是平台网页能用起来的前提。

### 13.5 实测记录（无头 Chrome 真实加载，不是 curl）

```
桌面双击版：HOOK/UI/自动登录/#/ai 全就绪 → 点「+ 新对话」→ 输入 → 点「发送」
          → 真模型 1118 字符回复 → 4 张步骤卡 / 6 个分节标题
          → 状态条「已连接真实 AI · deepseek-flash」→ 本地会话回写成功
平台 8000 ：?autologin=1 → 自动登录 → 建会话 → 发送 → 982 字符真模型回复
          → 富文本 4 步骤 / 7 分节 → 无 Invalid URL 报错
试验台    ：三档风格分别 977 / 528 / 803 字符，均无【】残留，均带数据库依据脚注
服务      ：/healthz 8 张 AI 表；演示库已复原为 140 分钟 / 40% / 2 个薄弱点
三个页面全部脚本 node --check 通过；4 个 Python 文件 py_compile 通过。
```

答辩口径不变：**答疑与报告正文没有逐数值校验**（只有调整建议有 evidence 校验），
按 HARD_RULES 第 4 条仍需用户核实、教师端可覆写；页脚已把这句写进答案里。

### 13.6 首次进入「学习计划」弹窗（2026-11-24 再补充）

用户要求：第一次打开学习计划板块就先问「要不要按 AI 建议定制」；选「否」完全不干预、用户自己键计划；
选「是」才由网页里的 AI 依据真实数据生成；并把右上角「已连接真实 AI · deepseek-flash」和答疑风格等选项
一起收进这个开始弹窗。已落地，**桌面双击版与完整平台 8000 都可用**。

**新增/改动**

| 文件 | 内容 |
|---|---|
| `deploy/ai_plan_wizard.js` | 新增，向导全部前端逻辑（原生 JS，无依赖） |
| `deploy/build_ai_ui.py` | 幂等注入向导到 `web/index.html` 与桌面副本；删除旧右上角状态条与风格下拉 |
| `deploy/app/services/ai_engine.py` | `AVAILABLE_MODELS` 白名单、按请求切模型；`run_plan_generate(..., persist=False)` 预览态；`run_onboard_decide()` 三选一落库 |
| `deploy/ai_service.py` | 新端点 `POST /ai/options`、`POST /ai/plan/onboard/decide`；`/ai/plan/generate` 支持 `preview=1`；`/healthz` 返回 `available_models` |
| `deploy/_desktop_source_backup.html` | 桌面单文件网页源文件备份，桌面文件被清理也能重新生成 |

**新端点**

```
POST /ai/options                {"user_id":3,"model":"deepseek-flash","style":"简洁速答"}
   → 记住该用户的会话档位；后端 call_ai() 不带 model/style，所以由服务端按 user_id 兜底，
     让平台 8000 的答疑/报告/批改也跟着弹窗选择走。

POST /ai/plan/generate          {"preview":1,"plan_mode":"补薄弱点","daily_minutes":45,
                                 "exam_date":"2026-12-24","priority":"按薄弱点自动",
                                 "model":"deepseek-flash","user_id":3}
   → 只返回预览，不写 study_plans / plan_tasks；返回 stats / stats_range / diagnosis / tasks。

POST /ai/plan/onboard/decide   {"plan":<上一步的 data>,"decision":"accepted|partial|rejected",
                                 "accepted_indexes":[0,2],"reject_reason":"时间不够","user_id":3}
   → 这一步才落库：accepted 归档旧 active、写入全部任务；partial 只写勾选任务；
     rejected 计划表零改动，拒绝原因回写 ai_preference.reject_reasons。
```

**交互与触发器**

- 触发：`location.hash` 变成 `#/plan` 时（`hashchange` + 首屏延时检测），且
  `localStorage.lp_ai_wizard_seen_v1` 未设置 → 弹窗。**只问一次**。
- 「否」/ 点 × / 点遮罩：关窗 + 写标记，**零 AI 请求、零写库**，以后不再弹。
- 「是」：意愿四项（目标模式 / 每日分钟 / 考试日期 / 优先模块）+ 模型 / 答疑风格 / 连接状态，
  全部收在同一个弹窗里；右上角只剩一个「AI 设置」小胶囊用于手动重开。
- 结果页显示 SQL 事实（学习分钟、完成率、薄弱点数、数据区间）、诊断、编号任务卡，
  底部三选一；采纳后桌面版写 `__LPDB__`，平台版刷新读 `/api/v1/plans`（同一份 SQLite）。
- 想重新演示首弹：控制台执行 `window.AIPlanWizard.reset()`，或点右上角「AI 设置」重新打开设置页。

**注意**

- 桌面 `学习平台-完整版(双击打开).html`、`学习平台-AI助手(双击打开).html`、
  `学习平台-AI-双击打开.bat` 曾被系统清理进回收站，已原样复制回来，并在 `deploy/` 留了源文件备份；
  `build_ai_ui.py` 现在找不到桌面源文件时会自动改用备份，重复运行不会叠加。
- `ai_llm.env` 含 DeepSeek 密钥，**勿提交、勿截图**；这份说明里没有写任何密钥。

**实测（无头 Chrome 真实点击，非 curl）**

```
首次弹出询问 / 右上角旧状态条已移除 / 弹窗内显示「已连接真实 AI · deepseek-flash」
「否」→ 关闭并记住选择；reset 后再次进入会重新询问
「是」→ 意愿四项 + 模型 + 风格齐全 → 真模型生成 4 条任务
     → 数据依据 140 分钟 / 完成率 40% / 2 个薄弱点 → 三选一按钮齐全
采纳 → 桌面版 localStorage 出现 AI 计划（4 任务）；8000 /api/v1/plans 返回同一份计划
保留原计划（原因「时间不够」）→ applied=0、学习计划表零改动、原因回写偏好
测试后 seed_ai_data.py --reset --all 复原演示库：140 分钟 / 40% / 2 个薄弱点
```

### 13.7 默认打开首页 + 桌面网页重新落地（2026-11-24 晚补充）

> 用户反馈「桌面上那个还是原来的」「改成打开是首页界面」。原因：网页虽已注入向导，
> 但 `DESKTOP_HEAD` 里 `location.hash = '#/ai'` 让每次打开都直接进 AI 工具页，看起来和旧版一样。

改动内容：

| 文件 | 改动 |
|---|---|
| `deploy/build_ai_ui.py` | 取消强制跳 `#/ai`，无 hash 时设为 `#/`；桌面输出两份成品（新增 `学习平台-双击打开.html`）；每次构建同步写工程根目录成品备份 |
| 桌面 `学习平台-双击打开.html`、`学习平台-AI助手(双击打开).html` | 重新生成，两文件内容一致，均带真 AI + 首次计划向导，打开即首页 |
| 桌面 `学习平台-AI-双击打开.bat` | 提示文案改为首页；仍负责检测 8020 端口并拉起 `ai_service.py` |
| 工程根 `完整平台+AI-双击启动.bat` | 启动 URL 由 `?autologin=1#/ai` 改为 `?autologin=1#/` |

演示路径：**双击桌面网页 → 首页 → 点「学习计划」→ 首次弹 AI 定制向导 → 选「是」填意愿 →
预览 → 三选一裁决**；想直接提问则点「AI 助手」。

实测（无头 Chrome 真实加载，非 curl）：桌面两个网页 + `http://127.0.0.1:8000/?autologin=1#/`
三个入口均为 `hash === '#/'`、首页正文可见、首页不自动弹窗、`AIPlanWizard` 已注入、
「AI 设置」入口存在；点「学习计划」后首弹出现并显示「已连接真实 AI · deepseek-flash」；
选「否」关窗并记住选择、返回首页正常 —— 全部通过。

桌面文件曾被系统反复清理进回收站；现在源文件在 `deploy/_desktop_source_backup.html`，
成品在工程根目录也有一份，重新跑 `python build_ai_ui.py` 即可一键补回，重复运行幂等。

### 13.8 计划输出升级：板块拆解 + 一键跳转（2026-11-24 晚补充）

用户要求不要只列「听力主旨题」这种一句话任务，要像拆算术（加减乘除）那样按板块拆细并附跳转。

**新输出契约**（`/ai/plan/generate` 和预览数据都返回，旧字段全部保留）：

```json
{"title":"", "diagnosis":"",
 "phases":[{"name":"听力","goal":"","subtopics":["短篇新闻","长对话","听力篇章"]}],
 "syllabus_subject":"CET4",
 "tasks":[{"date":"","title":"","description":"板块：听力 › 短篇新闻｜…",
           "course_id":1,"knowledge_point":"","reason":"",
           "phase":"听力","subtopic":"短篇新闻",
           "resource_type":"course|practice|words|materials|mistakes|ai|report|community",
           "resource_label":"去课程","resource_url":"#/course/1"}]}
```

- 新增常量/函数（都在 `app/services/ai_engine.py`）：`SUBJECT_SYLLABUS`、`SYLLABUS_KEYWORDS`、
  `RESOURCE_LABELS`、`syllabus_for()`、`_guess_resource_type()`、`resource_url_for()`、
  `normalize_plan()`、`skeleton_by_name()`。
- `resource_url` 由服务端生成、不信任模型输出；`run_plan_generate()` 与 `run_onboard_decide()`
  都会把它写进 `plan_tasks.resource_url`（此前是写死的 `None`）。
- 一级板块优先取真实课程 `courses.outline` 章节；用户选了优先模块则以用户为准，
  不受课程章节干扰（选高等数学 → 高数/线代/概率，选英语词汇 → 高频词/词汇运用）。
- 前端 `ai_plan_wizard.js` 结果页按板块分组，显示子知识点标签，每条任务右侧有跳转按钮；
  点击先收起弹窗再改 hash，且**不写** `lp_ai_wizard_seen_v1`，所以还能回来继续裁决。
- 平台计划页无需改 Vue：`StudyPlan.vue` 本来就会把 `resource_url` 变成可点链接、
  把 `course_id` 变成课程详情跳转。

**登录/注册**：源文件与微信原件的 SHA256 一致（均为 `c0517041cf649300`），
桌面成品只在 `<head>` 注入脚本；实测退出后「登录」「注册」两个弹窗及用户名/密码/邮箱字段都在。

### 13.9 桌面单文件覆盖约定（2026-11-24 晚补充）

> 用户要求：每次改动直接生成到桌面并替换旧版，不要留多个版本让人分不清。

- 桌面**只维护一份网页** `学习平台-双击打开.html` 和一个启动脚本 `学习平台-AI-双击打开.bat`；
  以后每次改 AI 逻辑，跑 `python deploy/build_ai_ui.py` 就会**原地覆盖**这两份文件，不再生成别名副本。
- 旧的别名 `学习平台-AI助手(双击打开).html` 已按用户确认移入系统回收站（可还原），桌面不再保留。
- 工程根目录 `学习平台-AI助手(双击打开)-工程备份.html` 与 `学习平台-AI-双击打开-工程备份.bat`
  每次构建同步刷新；桌面文件再被系统清理时，直接复制回来即可。
- 13.7 / 13.8 中「桌面两份成品」的描述为历史记录，**以本节为准**。

### 13.10 取消右上角入口 + 目标/专业/板块问卷（2026-11-24 深夜补充）

> 用户反馈：右上角的「AI 设置」挡住登录；改为只在首次进入「学习计划」弹卡片，
> 先问考研/四级/六级，考研再问专业和板块，四六级问单词/语法/听力等。

- `ai_plan_wizard.js` 删除 `aiw-pill` 的 DOM、CSS 与状态回写；**页面右上角没有任何 AI 入口**，
  卡片只在 `isPlanRoute()` 且未 `lp_ai_wizard_seen_v1` 时出现。`window.AIPlanWizard.open()` 仅保留给控制台调试。
- 卡片步骤：0 询问 → 1 考试目标 → 2 专业/板块多选 → 3 主观约束与模型风格 → 4 生成中 → 5 裁决。
  主观约束含设计方案 11.2 的目标模式 / 每日分钟 / 考试日期 / 优先模块，优先模块自动联动已选板块。
- 新增请求字段（`/ai/plan/generate`）：

```json
{"user_id":3,"preview":true,"goal":"考研","major":"计算机",
 "subjects":["数据结构","计算机网络","高等数学"],
 "plan_mode":"补薄弱点","daily_minutes":45,"exam_date":"2026-12-24","priority":"数据结构"}
```

- `ai_plan_constraint` 新增 `goal / major / subjects` 三列；老库启动 AI 服务时由 `Store.__init__` 自动
  `ALTER TABLE ... ADD COLUMN`，不需要手工改库。`subjects` 存 JSON 数组字符串。
- 后端新增 `MAJOR_SYLLABUS`（计算机/电子信息/机械/法学/经管/医学/其他）与 `CET_MODULES`（四级/六级），
  `syllabus_for()` 收到 `subjects` 时直接按用户所选板块生成 phases，课程章节不再带偏；
  Prompt 明确要求 phases 的 name 逐个使用用户所选板块名。
- 13.6 / 13.7 里「右上角小胶囊、手动重开入口」的口径已作废，**以本节为准**。
- 实测：无头 Chrome 点击首页无胶囊、登录注册弹窗完好；考研/计算机 3 板块问卷 → 真模型只生成这 3 板块、
  12 子知识点、4 条带跳转任务；四级分支只问 6 个英语模块。测试后演示库已复原。

**13.11 「点学习计划不弹窗」修复（首弹触发兜底）**
Vue Router 在支持 `pushState` 的浏览器里是用 `history.pushState` 改地址的，
**不会触发 `hashchange`**。因此用户从首页点顶部「学习计划」导航进入时，
原来只监听 `hashchange` 的向导不会弹出（只有刷新页面时才弹）。
`ai_plan_wizard.js` 的 `init()` 现同时采取三重触发：
`hashchange` + `popstate` + **每 400ms 轮询地址**（`setInterval(maybeShow, 400)`）。
`maybeShow()` 内部有 `state.open` / `seen()` 双重守卫，轮询不会重复弹窗，
也不会在用户选过「否」之后再次打扰。无头 Chrome 复测：
点顶部导航 → `mask=flex` 首弹；点「否」→ `seen=1` 且关窗；重新打开计划页 → 不再弹。

**13.12 计划页常驻入口（seen 残留的最终解法）**
用户反馈「点了学习计划还是不弹」：本地 `localStorage.lp_ai_wizard_seen_v1=1` 残留
（之前点过「否」/关闭）时，重装网页也清不掉，首弹永久不再出现。
`ensureEntry()` 在「我的学习计划」标题下挂一颗绿点按钮「AI 定制计划」：
- 位置在标题行内、页面左侧，不占右上角、不挡登录/注册与「+新建计划」；
- 幂等，由同一 400ms 轮询维护，Vue 重渲染后会自动补回；
- 点击先 `removeItem(KEY_SEEN)` 再 `openWizard(false)`，任何情况下都能重新走完整问卷。
实测：seen=1 时不自动弹但按钮在；点按钮 → 向导打开且 seen 清零；全新用户首弹仍正常。

**13.13 作业批改 + 学习报告接入页面（四项必做补齐）**
新脚本 `deploy/ai_extra_modules.js`，由 `build_ai_ui.py` 一并注入桌面成品与 `web/index.html`：
- **AI 助手页** → 页头下生成「💬 智能答疑 / 📝 作业批改」标签。批改面板提交到
  `POST /ai/homework/grade`（body 带 `user_id/problem_id/language/code/course_id`），
  展示 score/max_score、dimensions、issues、suggestions、knowledge_points、summary；
  切标签时隐藏/恢复原 `.chat-layout` 与 `.today-card`，不动原会话功能。
- **学习计划页** → 标题下生成紫色「📊 学习报告」按钮（与绿点向导并排），
  点击弹卡片，`GET /ai/report?period=week|month&user_id=`，展示 metrics 三项 + weak_points + 建议。
  注意单位：`avg_progress` 是百分数直接显示，`completion_rate` 是比例需 ×100。
- 两个模块均为轮询幂等注入（500ms），Vue 重渲染会自动补回；对外暴露
  `window.AIExtraModules.openGrade() / openReport() / reset()` 便于调试。
- 实测：真模型批改 Python 素数代码得 88 分/4 维度，报告周/月切换显示 140 分钟/39.86%/40%，
  登录注册完好；测试后 `seed_ai_data.py --reset --all` 复原演示库。

### 13.14 批改上传框架 + 计划保存/删除框架（本轮）
- `ai_extra_modules.js` 批改面板改为作业帮式：`aem-up-grid` 五个入口卡
  （photo/image/file/text/code），`switchUpload()` 切 pane；图片/文档用原生 file input + 拖拽，
  `handleFiles()` 显示已选文件名并亮出 `#aem-fw-note` 黄色框架提示（OCR/解析链路预留，不提交不写库）。
  只有 `code` 分支调 `/ai/homework/grade` 真评分，`text` 分支给占位提示。
- 计划页新增 `#aem-save-btn`「💾 保存计划」与 `#aem-plan-mgr` 管理卡：
  `planStore()` 桌面版读写 `__LPDB__.plans/tasks`（删除连带清 tasks）；平台版 mode='api' 抛
  「接口由前后端接入」提示，不碰真实库。删除经 `#aem-del-mask` 二次确认（不删除 / 确认删除）。
- 前后端对接点：图片/文档上传 `POST /api/v1/homework/upload`（OCR/解析后送 `/ai/homework/grade`）；
  平台版计划 CRUD `GET/POST/DELETE /api/v1/plans`。这两处本轮只留框架。
- 用户已停止 8000/8020 服务，本轮未重启；无服务下无头 Chrome 实测两卡片全部交互通过，
  演示库未触碰（plans=3、时长 140 分钟）。
