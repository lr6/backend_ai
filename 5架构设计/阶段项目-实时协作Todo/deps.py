"""
第五阶段 · 阶段项目 · Task 1 — deps.py
FastAPI 依赖：认人（从 token 里解出当前用户）

依赖方向：routers/* → deps.py → security.py / database.py / models.py
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

import models
import security
from database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def auth_error(detail: str = "invalid credentials") -> HTTPException:
    """统一造 401：必须带 WWW-Authenticate: Bearer。"""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    """Authorization: Bearer <token> → claims → 查库 → User。"""
    try:
        claims = security.decode_token(token, "access")
    except JWTError:
        raise auth_error("invalid token")

    user = db.get(models.User, claims["user_id"])
    if user is None:
        raise auth_error("invalid token")
    return user
