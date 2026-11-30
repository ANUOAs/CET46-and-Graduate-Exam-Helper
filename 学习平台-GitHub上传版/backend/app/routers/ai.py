"""AI 支撑：会话管理、消息存储、学习报告数据聚合。

说明：大模型调用由 AI 模块工程师负责。本模块提供
① 多轮对话的会话/消息持久化 ② AI 所需的数据查询接口，
并在 call_ai() 中预留对接点（配置 AI_API_BASE_URL 后即可切换为真实调用）。
"""
import json
import re
import urllib.request
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..services import ai_engine as AI_ENGINE
from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..utils import ok

router = APIRouter(prefix="/ai", tags=["AI 支撑"])


def _summarize_title(text: str) -> str:
    """把用户的第一句提问压成短标题，便于在列表中检索。"""
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    s = re.sub(
        r"^(帮我|麻烦帮我|请问一下|请问|问一下|我想问|我想知道|请教|求助|帮我一下|给我)[，,：: ]*",
        "", s,
    )
    s = re.sub(r"[?？!！。.,，、~～；;：:]+$", "", s)
    s = re.sub(r"[？?！!]", "", s).strip()
    if len(s) > 18:
        s = s[:18] + "…"
    return s or "新对话"


def call_ai(messages: list[dict]) -> str:
    """对接点：配置 AI_API_BASE_URL 后调用真实大模型，否则返回占位说明。"""
    if not settings.AI_API_BASE_URL:
        return "（AI 服务未配置）已记录你的问题，AI 工程师接入大模型后即可返回精准解答与知识点拓展。"
    try:
        payload = json.dumps({"messages": messages}).encode("utf-8")
        req = urllib.request.Request(
            settings.AI_API_BASE_URL,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {settings.AI_API_KEY}",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result.get("content") or result.get("answer") or str(result)
    except Exception as e:
        return f"AI 服务调用失败：{e}"


# 计划表可选项：与 deploy/ai_service.py 的目录保持一致，供平台 8000 联调。
# 全部 URL 由服务端按真实课程 id / 真实页面路由生成，不采信前端手写地址。
PLAN_MODULE_SPECS = [
    ("单词", "高频核心词", "words"), ("语法", "长难句拆解", "course"),
    ("听力", "短篇新闻精听", "course"), ("阅读", "仔细阅读专项", "practice"),
    ("写作", "三段式结构", "materials"), ("翻译", "段落汉译英", "materials"),
    ("真题", "整套限时演练", "practice"), ("错题", "错题复盘", "mistakes"),
    ("答疑", "向 AI 追问疑问", "ai"), ("报告", "查看学习报告", "report"),
    ("讨论", "参与学习讨论", "community"),
]
PLAN_VALID_ROUTES = {"#/", "#/dashboard", "#/courses", "#/plan",
                     "#/resources", "#/report", "#/ai", "#/community"}
PLAN_RESOURCE_LABELS = {
    "course": "去课程", "practice": "去做题", "words": "去背词",
    "materials": "看资料", "mistakes": "看错题", "ai": "问 AI",
    "report": "看报告", "community": "去讨论",
}
PLAN_AMOUNTS = {
    "words": "20 个词 + 5 个搭配", "practice": "1 组练习（限时）",
    "course": "15 分钟精讲", "materials": "1 节资料",
    "mistakes": "3 道错题复盘", "ai": "向 AI 追问 2 个疑问",
    "report": "看 1 份学习报告", "community": "参与 1 次讨论",
}
PLAN_MINUTES = {"words": 15, "practice": 20, "course": 20, "materials": 15,
                "mistakes": 15, "ai": 10, "report": 10, "community": 10}


def _safe_url(url) -> str | None:
    text = str(url or "").strip()
    if text in PLAN_VALID_ROUTES or re.fullmatch(r"#/course/\d+", text):
        return text
    return None


def _module_url(rtype, cid):
    course = f"#/course/{cid}" if cid else "#/courses"
    return {"course": course, "practice": course, "words": "#/resources",
            "materials": "#/resources", "mistakes": "#/report",
            "report": "#/report", "ai": "#/ai",
            "community": "#/community"}.get(rtype, course)


def _db_courses(db: Session) -> list[dict]:
    """SQLAlchemy 课程 → 目录格式；存在 course_catalog.json 时以网页真实目录优先。"""
    return [{"id": c.id, "title": c.title, "outline": c.outline}
            for c in db.query(models.Course).order_by(models.Course.id).all()]


def _plan_options(db: Session, constraints: dict | None = None) -> list[dict]:
    """按用户当前目标从网页真实课程目录出选项（与 AI 服务共用同一套逻辑）。"""
    ctx = AI_ENGINE.infer_plan_context(None, 0, constraints or {})
    built = AI_ENGINE.build_catalog_options(ctx, db_courses=_db_courses(db))
    return (AI_ENGINE._knowledge_options(ctx, built["default_course_id"])
            + built["options"])


@router.get("/plan/options", summary="计划表可选项（按考试目标筛选课程/章节/知识点）")
def plan_options(goal: str = "", major: str = "", subjects: str = "", hints: str = "",
                 manual: bool = False,
                 current: models.User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    constraints = {"goal": goal, "major": major, "subjects": subjects,
                   "hints": hints, "manual": manual}
    ctx = AI_ENGINE.infer_plan_context(None, current.id, constraints)
    opts = _plan_options(db, constraints)
    return ok({"options": opts,
               "groups": list(dict.fromkeys(o["group"] for o in opts)),
               "context": ctx,
               "note": "目录按当前目标从网页真实课程生成；跳转地址由服务端生成，用户不能手写"})


def _date10(value) -> str:
    """兼容 SQLite 时间串 / 前端 date 输入，统一成 YYYY-MM-DD。"""
    text = str(value or "")
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", text)
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else datetime.utcnow().strftime("%Y-%m-%d")


def _due_dt(value):
    return datetime.strptime(_date10(value) + " 00:00:00", "%Y-%m-%d %H:%M:%S")


@router.get("/plan/table", summary="AI 计划表：按日期查看全部任务")
def plan_table(
    plan_id: int | None = None,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(models.StudyPlan).filter(models.StudyPlan.user_id == current.id)
    q = q.filter(models.StudyPlan.id == plan_id) if plan_id else \
        q.filter(models.StudyPlan.status == "active")
    plan = q.order_by(models.StudyPlan.id.desc()).first()
    if not plan:
        return ok({"plan_id": None, "title": None, "tasks": []})
    rows = db.query(models.PlanTask).filter(models.PlanTask.plan_id == plan.id).order_by(
        models.PlanTask.due_date, models.PlanTask.id).all()
    tasks = []
    for t in rows:
        item = {c.name: getattr(t, c.name) for c in t.__table__.columns}
        item["date"] = _date10(t.due_date)
        item["due_date"] = item["date"] + "T00:00:00.000Z"
        tasks.append(item)
    return ok({"plan_id": plan.id, "title": plan.title,
               "end_date": plan.end_date.isoformat() if plan.end_date else None,
               "tasks": tasks})


def _merge_duplicate_tasks(db: Session, pid: int) -> int:
    """合并「同一天 + 同一标题」的重复任务，保留已完成 / 有跳转地址的一条。"""
    rows = db.query(models.PlanTask).filter(
        models.PlanTask.plan_id == pid).order_by(models.PlanTask.id).all()
    best, remove = {}, []
    for t in rows:
        key = (re.sub(r"[（(][^）)]*[）)]|\s+", "", str(t.title or "")),
               _date10(t.due_date))
        score = (2 if str(t.status or "") in ("completed", "done") else 0) + \
                (1 if t.resource_url else 0)
        if key not in best:
            best[key] = (score, t)
            continue
        prev_score, prev = best[key]
        if score > prev_score:
            remove.append(prev)
            best[key] = (score, t)
        else:
            remove.append(t)
    for t in remove:
        db.delete(t)
    return len(remove)


@router.post("/plan/dedupe", summary="合并计划表中同一天的重复任务")
def dedupe_plan_table(
    data: dict | None = None,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pid = int((data or {}).get("plan_id") or 0)
    q = db.query(models.StudyPlan).filter(models.StudyPlan.user_id == current.id)
    q = q.filter(models.StudyPlan.id == pid) if pid else \
        q.filter(models.StudyPlan.status == "active")
    plan = q.order_by(models.StudyPlan.id.desc()).first()
    if not plan:
        return ok({"plan_id": None, "removed": 0})
    removed = _merge_duplicate_tasks(db, plan.id)
    db.commit()
    return ok({"plan_id": plan.id, "removed": removed}, "重复任务已合并")


@router.post("/plan/table", summary="AI 计划表：用户手工调整后回写")
def save_plan_table(
    data: dict,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pid = int(data.get("plan_id") or 0)
    plan = db.query(models.StudyPlan).filter(
        models.StudyPlan.id == pid, models.StudyPlan.user_id == current.id).first()
    if not plan:
        raise HTTPException(404, "计划不存在")
    _merge_duplicate_tasks(db, pid)  # 清掉旧版保存 bug 的残留重复行
    for raw in data.get("deleted_ids") or []:
        try:
            tid = int(raw)
        except (TypeError, ValueError):
            continue
        db.query(models.PlanTask).filter(
            models.PlanTask.id == tid, models.PlanTask.plan_id == pid).delete()
    created, updated = [], []
    for item in data.get("tasks") or []:
        if not isinstance(item, dict):
            continue
        try:
            tid = int(item.get("id"))
        except (TypeError, ValueError):
            tid = None
        status = str(item.get("status") or "pending")
        if status == "done":
            status = "completed"
        if status not in ("pending", "completed", "overdue"):
            status = "pending"
        due = _due_dt(item.get("date") or item.get("due_date"))
        opt_key = str(item.get("option_key") or "").strip()
        if opt_key.startswith("keep:") and tid:
            task = db.query(models.PlanTask).filter(
                models.PlanTask.id == tid, models.PlanTask.plan_id == pid).first()
            if task:
                task.due_date, task.status = due, status
                updated.append(tid)
            continue
        resolved = AI_ENGINE.resolve_catalog_key(
            opt_key, db_courses=_db_courses(db)) if opt_key else None
        if resolved:
            title = f"{resolved['title']}（{resolved['amount']}）"[:150]
            description = f"板块：{resolved['phase']} › {resolved['subtopic']}"[:500]
            resource_url = resolved["resource_url"]
            course_id = resolved["course_id"]
        else:
            title = str(item.get("title") or "学习任务")[:150]
            description = str(item.get("description") or "")[:500]
            resource_url = _safe_url(item.get("resource_url"))
            course_id = item.get("course_id")
        payload = {
            "title": title, "description": description,
            "resource_url": resource_url, "due_date": due,
            "status": status, "course_id": course_id,
        }
        task = db.query(models.PlanTask).filter(
            models.PlanTask.id == tid, models.PlanTask.plan_id == pid).first() if tid else None
        if task:
            for k, v in payload.items():
                setattr(task, k, v)
            updated.append(tid)
        else:
            task = models.PlanTask(plan_id=pid, **payload)
            db.add(task)
            db.flush()
            created.append(task.id)
    deduplicated = _merge_duplicate_tasks(db, pid)  # 提交里若仍有同一天相同内容再合并一次
    db.commit()
    return ok({"updated": updated, "created": created, "deduplicated": deduplicated,
               "deleted": data.get("deleted_ids") or []}, "计划表已保存")


@router.post("/plan/rollover", summary="未完成任务的跨天处理")
def plan_rollover(
    data: dict,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pid = int(data.get("plan_id") or 0)
    plan = db.query(models.StudyPlan).filter(
        models.StudyPlan.id == pid, models.StudyPlan.user_id == current.id).first()
    if not plan:
        raise HTTPException(404, "计划不存在")
    strategy = str(data.get("strategy") or "keep")
    today = datetime.utcnow().strftime("%Y-%m-%d")
    wanted = set()
    for raw in data.get("task_ids") or []:
        try:
            wanted.add(int(raw))
        except (TypeError, ValueError):
            continue
    tasks = db.query(models.PlanTask).filter(
        models.PlanTask.plan_id == pid, models.PlanTask.id.in_(wanted)).all() if wanted else []
    overdue = [t for t in tasks if t.status == "pending" and _date10(t.due_date) < today]
    moved = []
    if strategy == "today":
        for t in overdue:
            t.due_date = _due_dt(today)
            moved.append({"id": t.id, "to": today})
    elif strategy == "redistribute":
        end = _date10(plan.end_date) if plan.end_date else today
        try:
            left = max(1, min(14, (datetime.strptime(end, "%Y-%m-%d") -
                                   datetime.strptime(today, "%Y-%m-%d")).days + 1))
        except ValueError:
            left = 7
        for i, t in enumerate(overdue):
            d = (datetime.strptime(today, "%Y-%m-%d") + timedelta(days=i % left)).strftime("%Y-%m-%d")
            t.due_date = _due_dt(d)
            moved.append({"id": t.id, "to": d})
    db.commit()
    return ok({"strategy": strategy, "moved": moved,
               "note": f"已处理 {len(moved)} 条未完成任务"}, "跨天处理完成")


@router.post("/sessions", summary="创建对话会话")
def create_session(
    data: schemas.AISessionCreate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = models.AISession(user_id=current.id, title=data.title)
    db.add(session)
    db.commit()
    db.refresh(session)
    return ok({"id": session.id, "title": session.title}, "会话已创建")


@router.get("/sessions", summary="我的会话列表")
def list_sessions(
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = db.query(models.AISession).filter(
        models.AISession.user_id == current.id
    ).order_by(models.AISession.created_at.desc()).all()
    # 兼容旧数据：已有聊天记录但仍叫「新对话」的会话，用第一条提问补上总结标题
    changed = False
    for sess in items:
        if sess.title == "新对话" or not sess.title:
            first = db.query(models.AIMessage).filter(
                models.AIMessage.session_id == sess.id,
                models.AIMessage.role == "user",
            ).order_by(models.AIMessage.created_at.asc()).first()
            if first and first.content:
                sess.title = _summarize_title(first.content)
                changed = True
    if changed:
        db.commit()
    return ok([schemas.AISessionOut.model_validate(i).model_dump() for i in items])


@router.get("/sessions/{session_id}", summary="会话详情（含历史消息）")
def get_session(
    session_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = db.query(models.AISession).filter(
        models.AISession.id == session_id,
        models.AISession.user_id == current.id,
    ).first()
    if not session:
        raise HTTPException(404, "会话不存在")
    data = schemas.AISessionOut.model_validate(session).model_dump()
    data["messages"] = [
        schemas.AIMessageOut.model_validate(m).model_dump()
        for m in sorted(session.messages, key=lambda x: x.created_at)
    ]
    return ok(data)


@router.post("/sessions/{session_id}/messages", summary="发送消息（多轮对话）")
def send_message(
    session_id: int,
    data: schemas.AIMessageCreate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = db.query(models.AISession).filter(
        models.AISession.id == session_id,
        models.AISession.user_id == current.id,
    ).first()
    if not session:
        raise HTTPException(404, "会话不存在")

    # 首问概括：若该会话还没有用户消息且标题仍是「新对话」，用本条提问生成标题
    if session.title == "新对话" or not session.title:
        has_user = db.query(models.AIMessage).filter(
            models.AIMessage.session_id == session_id,
            models.AIMessage.role == "user",
        ).first()
        if not has_user:
            session.title = _summarize_title(data.content)

    # 取历史上下文（最近 10 条）
    history = db.query(models.AIMessage).filter(
        models.AIMessage.session_id == session_id
    ).order_by(models.AIMessage.created_at.desc()).limit(10).all()
    messages = [
        {"role": m.role, "content": m.content}
        for m in reversed(history)
    ]
    messages.append({"role": "user", "content": data.content})

    db.add(models.AIMessage(session_id=session_id, role="user", content=data.content))
    answer = call_ai(messages)
    db.add(models.AIMessage(session_id=session_id, role="assistant", content=answer))
    db.commit()
    return ok({"answer": answer}, "发送成功")


@router.get("/report", summary="学习报告数据（周/月，供AI生成报告）")
def learning_report(
    period: str = "week",
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    days = 7 if period == "week" else 30
    start = datetime.utcnow() - timedelta(days=days)
    progresses = db.query(models.LearningProgress).filter(
        models.LearningProgress.user_id == current.id,
        models.LearningProgress.updated_at >= start,
    ).all()
    total_study_seconds = sum(p.last_position for p in progresses)
    avg_progress = round(sum(p.progress for p in progresses) / len(progresses), 2) if progresses else 0
    return ok({
        "period": period,
        "course_count": len({p.course_id for p in progresses}),
        "total_study_minutes": round(total_study_seconds / 60, 1),
        "avg_progress": avg_progress,
        "records": [
            {"course_id": p.course_id, "progress": p.progress, "last_position": p.last_position}
            for p in progresses
        ],
    })
