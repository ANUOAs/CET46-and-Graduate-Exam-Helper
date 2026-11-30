"""定时任务：每日 08:00 扫描到期任务与计划，生成站内通知。

这是"AI助手每天提醒"的触发引擎——后端负责调度与推送，
AI 工程师负责把通知内容生成得更自然语言化。
"""
from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from ..database import SessionLocal
from ..models import PlanTask, StudyPlan, Notification


def create_due_notifications():
    """扫描明日到期的任务/计划，为对应用户生成通知（幂等：同日同类不重复）。"""
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        today = now.date()
        tomorrow = today + timedelta(days=1)
        tomorrow_start = datetime.combine(tomorrow, datetime.min.time())
        tomorrow_end = datetime.combine(tomorrow, datetime.max.time())

        # 1. 任务到期提醒
        tasks = db.query(PlanTask).filter(
            PlanTask.status == "pending",
            PlanTask.due_date >= tomorrow_start,
            PlanTask.due_date < tomorrow_end,
        ).all()
        for task in tasks:
            plan = db.query(StudyPlan).filter(StudyPlan.id == task.plan_id).first()
            if not plan:
                continue
            exists = db.query(Notification).filter(
                Notification.user_id == plan.user_id,
                Notification.type == "task_due",
                Notification.related_id == task.id,
                Notification.created_at >= now - timedelta(hours=12),
            ).first()
            if exists:
                continue
            resource = f"\n资源：{task.resource_url}" if task.resource_url else ""
            db.add(Notification(
                user_id=plan.user_id,
                type="task_due",
                title=f"任务到期提醒：{task.title}",
                content=f"你的任务「{task.title}」将于明日到期。{resource}",
                related_id=task.id,
            ))

        # 2. 计划到期提醒
        plans = db.query(StudyPlan).filter(
            StudyPlan.status == "active",
            StudyPlan.end_date >= tomorrow_start,
            StudyPlan.end_date < tomorrow_end,
        ).all()
        for plan in plans:
            exists = db.query(Notification).filter(
                Notification.user_id == plan.user_id,
                Notification.type == "plan_due",
                Notification.related_id == plan.id,
                Notification.created_at >= now - timedelta(hours=12),
            ).first()
            if not exists:
                db.add(Notification(
                    user_id=plan.user_id,
                    type="plan_due",
                    title=f"学习计划即将到期：{plan.title}",
                    content=f"你的学习计划「{plan.title}」将于明日到期，请检查任务完成情况。",
                    related_id=plan.id,
                ))
        db.commit()
    finally:
        db.close()


_scheduler = None


def start_scheduler():
    global _scheduler
    if _scheduler and _scheduler.running:
        return _scheduler
    _scheduler = BackgroundScheduler(timezone="Asia/Shanghai")
    _scheduler.add_job(create_due_notifications, CronTrigger(hour=8, minute=0))
    _scheduler.start()
    return _scheduler
