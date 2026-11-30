"""后台管理：用户管理、平台统计、评论审核。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_admin
from ..utils import ok, Pagination

router = APIRouter(prefix="/admin", tags=["后台管理"])


@router.get("/users", summary="[管理员] 用户列表")
def list_users(
    page: Pagination = Depends(),
    _: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    total = db.query(models.User).count()
    items = db.query(models.User).order_by(models.User.created_at.desc()).offset(
        page.offset
    ).limit(page.page_size).all()
    return ok({
        "total": total,
        "items": [schemas.UserOut.model_validate(i).model_dump() for i in items],
    })


@router.put("/users/{user_id}/status", summary="[管理员] 启用/禁用用户")
def toggle_user_status(
    user_id: int,
    status: bool,
    _: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(404, "用户不存在")
    user.status = status
    db.commit()
    return ok(message="用户状态已更新")


@router.put("/users/{user_id}/role", summary="[管理员] 修改用户角色")
def change_user_role(
    user_id: int,
    role: str,
    _: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if role not in ("student", "teacher", "admin"):
        raise HTTPException(400, "角色非法")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(404, "用户不存在")
    user.role = role
    db.commit()
    return ok(message="角色已更新")


@router.get("/stats", summary="[管理员] 平台数据概览")
def stats(
    _: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    return ok({
        "users": db.query(models.User).count(),
        "courses": db.query(models.Course).count(),
        "categories": db.query(models.CourseCategory).count(),
        "comments": db.query(models.Comment).count(),
        "questions": db.query(models.Question).count(),
        "notifications": db.query(models.Notification).count(),
    })
