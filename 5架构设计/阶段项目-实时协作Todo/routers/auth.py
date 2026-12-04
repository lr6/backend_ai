"""
第五阶段 · 阶段项目 · Task 1 — routers/auth.py
认证路由：注册 / 登录 / 刷新

和第四阶段阶段项目一样，唯一的差别是 import 的模块都是本项目的。
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas
import security
from database import get_db
from deps import auth_error

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    """注册：查重 → 哈希密码 → 入库。"""
    if db.scalar(select(models.User).where(models.User.username == payload.username)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="username already taken")

    user = models.User(
        username=payload.username,
        email=payload.email,
        password_hash=security.hash_password(payload.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="username already taken"
        ) from None

    db.refresh(user)
    return user


@router.post("/login", response_model=schemas.TokenPair)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """OAuth2 password flow：收 form，不发 JSON。两种失败同一个提示。"""
    user = db.scalar(select(models.User).where(models.User.username == form.username))
    if user is None or not security.verify_password(form.password, user.password_hash):
        raise auth_error()
    return {
        "access_token": security.create_access_token(user.id),
        "refresh_token": security.create_refresh_token(user.id),
    }


@router.post("/refresh", response_model=schemas.TokenPair)
def refresh(payload: schemas.RefreshRequest, db: Session = Depends(get_db)):
    """refresh token 换一套新 token（access + refresh 都重签）。"""
    try:
        claims = security.decode_token(payload.refresh_token, "refresh")
    except JWTError:
        raise auth_error("invalid refresh token")

    user = db.get(models.User, claims["user_id"])
    if user is None:
        raise auth_error("invalid refresh token")
    return {
        "access_token": security.create_access_token(user.id),
        "refresh_token": security.create_refresh_token(user.id),
    }
