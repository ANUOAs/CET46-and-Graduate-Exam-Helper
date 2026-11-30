"""通知中心：站内信列表、已读管理、手动触发扫描。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_user, get_current_admin
from ..services.scheduler import create_due_notifications
from ..utils import ok

router = APIRouter(prefix="/notifications", tags=["通知中心"])


@router.get("", summary="我的通知")
def list_notifications(
    unread_only: bool = False,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(models.Notification).filter(models.Notification.user_id == current.id)
    if unread_only:
        q = q.filter(models.Notification.is_read == False)
    items = q.order_by(models.Notification.created_at.desc()).all()
    return ok([schemas.NotificationOut.model_validate(i).model_dump() for i in items])


@router.post("/{notify_id}/read", summary="标记已读")
def mark_read(
    notify_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.query(models.Notification).filter(
        models.Notification.id == notify_id,
        models.Notification.user_id == current.id,
    ).first()
    if not item:
        return ok(message="通知不存在")
    item.is_read = True
    db.commit()
    return ok(message="已标记为已读")


@router.post("/read-all", summary="全部标为已读")
def read_all(
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(models.Notification).filter(
        models.Notification.user_id == current.id,
        models.Notification.is_read == False,
    ).update({"is_read": True})
    db.commit()
    return ok(message="已全部标为已读")


@router.post("/scan", summary="[管理员] 手动触发到期扫描（答辩演示用）")
def manual_scan(_: models.User = Depends(get_current_admin)):
    create_due_notifications()
    return ok(message="扫描完成，通知已生成")
