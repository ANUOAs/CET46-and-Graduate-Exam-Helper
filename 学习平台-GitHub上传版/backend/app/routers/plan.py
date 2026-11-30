"""学习计划：计划CRUD、任务项、进度追踪。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_user
from ..utils import ok

router = APIRouter(prefix="/plans", tags=["学习计划"])


@router.post("", summary="创建学习计划")
def create_plan(
    data: schemas.PlanCreate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = models.StudyPlan(user_id=current.id, **data.model_dump())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return ok(schemas.PlanOut.model_validate(plan).model_dump(), "计划已创建")


@router.get("", summary="我的学习计划列表")
def list_plans(
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = db.query(models.StudyPlan).filter(
        models.StudyPlan.user_id == current.id
    ).order_by(models.StudyPlan.created_at.desc()).all()
    return ok([schemas.PlanOut.model_validate(i).model_dump() for i in items])


@router.get("/{plan_id}", summary="计划详情（含任务）")
def get_plan(
    plan_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = db.query(models.StudyPlan).filter(
        models.StudyPlan.id == plan_id,
        models.StudyPlan.user_id == current.id,
    ).first()
    if not plan:
        raise HTTPException(404, "计划不存在")
    return ok(schemas.PlanOut.model_validate(plan).model_dump())


@router.put("/{plan_id}", summary="编辑计划")
def update_plan(
    plan_id: int,
    data: schemas.PlanUpdate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = db.query(models.StudyPlan).filter(
        models.StudyPlan.id == plan_id,
        models.StudyPlan.user_id == current.id,
    ).first()
    if not plan:
        raise HTTPException(404, "计划不存在")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(plan, field, value)
    db.commit()
    db.refresh(plan)
    return ok(schemas.PlanOut.model_validate(plan).model_dump(), "计划已更新")


@router.delete("/{plan_id}", summary="删除计划")
def delete_plan(
    plan_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = db.query(models.StudyPlan).filter(
        models.StudyPlan.id == plan_id,
        models.StudyPlan.user_id == current.id,
    ).first()
    if not plan:
        raise HTTPException(404, "计划不存在")
    db.delete(plan)
    db.commit()
    return ok(message="计划已删除")


# ---------------------------------------------------------------- 任务项
@router.post("/{plan_id}/tasks", summary="添加任务项")
def add_task(
    plan_id: int,
    data: schemas.TaskCreate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = db.query(models.StudyPlan).filter(
        models.StudyPlan.id == plan_id,
        models.StudyPlan.user_id == current.id,
    ).first()
    if not plan:
        raise HTTPException(404, "计划不存在")
    task = models.PlanTask(plan_id=plan_id, **data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return ok(schemas.TaskOut.model_validate(task).model_dump(), "任务已添加")


@router.put("/tasks/{task_id}", summary="编辑/完成任务")
def update_task(
    task_id: int,
    data: schemas.TaskUpdate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(models.PlanTask).join(models.StudyPlan).filter(
        models.PlanTask.id == task_id,
        models.StudyPlan.user_id == current.id,
    ).first()
    if not task:
        raise HTTPException(404, "任务不存在")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return ok(schemas.TaskOut.model_validate(task).model_dump(), "任务已更新")


@router.delete("/tasks/{task_id}", summary="删除任务")
def delete_task(
    task_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(models.PlanTask).join(models.StudyPlan).filter(
        models.PlanTask.id == task_id,
        models.StudyPlan.user_id == current.id,
    ).first()
    if not task:
        raise HTTPException(404, "任务不存在")
    db.delete(task)
    db.commit()
    return ok(message="任务已删除")


@router.get("/tasks/today", summary="今日任务（AI提醒数据源）")
def today_tasks(
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """返回今天到期及未完成的任务，AI助手据此生成每日提醒。"""
    from datetime import datetime, timedelta
    today = datetime.utcnow().date()
    tomorrow = today + timedelta(days=1)
    tasks = db.query(models.PlanTask).join(models.StudyPlan).filter(
        models.StudyPlan.user_id == current.id,
        models.PlanTask.status == "pending",
        models.PlanTask.due_date != None,
        models.PlanTask.due_date >= today,
        models.PlanTask.due_date < tomorrow,
    ).all()
    return ok([schemas.TaskOut.model_validate(t).model_dump() for t in tasks])
