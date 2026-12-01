"""认证与用户：注册、登录、个人资料、密码重置。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_user
from ..security import hash_password, verify_password, create_access_token
from ..utils import ok

router = APIRouter(prefix="/auth", tags=["认证与用户"])


@router.post("/register", summary="用户注册")
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.username == data.username).first():
        raise HTTPException(400, "用户名已存在")
    if data.email and db.query(models.User).filter(models.User.email == data.email).first():
        raise HTTPException(400, "邮箱已被注册")
    # 注册入口只允许成为学生；教师/管理员由后台或初始化脚本创建，
    # 避免外部用户通过构造请求把自己注册成管理员。
    user = models.User(
        username=data.username,
        hashed_password=hash_password(data.password),
        email=data.email,
        real_name=data.real_name,
        role="student",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return ok(schemas.UserOut.model_validate(user).model_dump(), "注册成功")


@router.post("/login", summary="登录获取 JWT")
def login(data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == data.username).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(401, "用户名或密码错误")
    if not user.status:
        raise HTTPException(403, "用户已被禁用")
    token = create_access_token({"sub": user.username, "role": user.role, "uid": user.id})
    return ok({
        "access_token": token,
        "token_type": "bearer",
        "user": schemas.UserOut.model_validate(user).model_dump(),
    }, "登录成功")


@router.get("/me", summary="获取当前用户")
def me(current: models.User = Depends(get_current_user)):
    return ok(schemas.UserOut.model_validate(current).model_dump())


@router.put("/me", summary="修改个人资料")
def update_me(
    data: schemas.UserUpdate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(current, field, value)
    db.commit()
    db.refresh(current)
    return ok(schemas.UserOut.model_validate(current).model_dump(), "资料已更新")


@router.post("/reset-password", summary="修改密码")
def reset_password(
    data: schemas.PasswordReset,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(data.old_password, current.hashed_password):
        raise HTTPException(400, "原密码不正确")
    current.hashed_password = hash_password(data.new_password)
    db.commit()
    return ok(message="密码已修改")
