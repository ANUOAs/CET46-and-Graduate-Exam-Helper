"""依赖注入：JWT 当前用户与角色权限守卫。"""
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import get_db
from .security import decode_access_token
from .models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_current_user_optional(
    token: Optional[str] = Depends(oauth2_scheme_optional),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """可选登录：带有效 token 时返回用户，否则返回 None（不抛 401）。"""
    if not token:
        return None
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        return None
    return db.query(User).filter(User.username == payload["sub"]).first()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效或已过期的令牌",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise credentials_error
    user = db.query(User).filter(User.username == payload["sub"]).first()
    if user is None:
        raise credentials_error
    if not user.status:
        raise HTTPException(status_code=403, detail="用户已被禁用")
    return user


def require_roles(*roles: str):
    """角色守卫工厂：如 require_roles('admin')、require_roles('teacher','admin')"""
    def checker(current: User = Depends(get_current_user)) -> User:
        if current.role not in roles:
            raise HTTPException(status_code=403, detail="权限不足，需要角色：" + "/".join(roles))
        return current
    return checker


get_current_admin = require_roles("admin")
get_current_teacher = require_roles("teacher", "admin")
