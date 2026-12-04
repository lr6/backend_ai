"""
第五阶段 · 阶段项目 · Task 1 — security.py
密码哈希 + JWT 签发/校验（纯函数层：不碰数据库、不碰 FastAPI）

和第四阶段阶段项目完全一样，密钥从 config.py 读。
"""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

import config

SECRET_KEY = config.SECRET_KEY
ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ===== 密码 =====
def hash_password(password: str) -> str:
    """明文密码 → bcrypt 哈希串（每次结果不同，盐随机）。"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """校验明文和哈希是否匹配。"""
    return pwd_context.verify(plain_password, password_hash)


# ===== JWT =====
def create_access_token(user_id: int, expires_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    """签发 access token（type=access，15 分钟）。"""
    payload = {
        "user_id": user_id,
        "type": "access",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(user_id: int, expires_days: int = REFRESH_TOKEN_EXPIRE_DAYS) -> str:
    """签发 refresh token（type=refresh，30 天）。"""
    payload = {
        "user_id": user_id,
        "type": "refresh",
        "exp": datetime.now(timezone.utc) + timedelta(days=expires_days),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str, expected_type: str) -> dict:
    """
    验签 + 校验过期 + 校验 token 类型，返回 payload。

    签名不对 / 过期 → jose 抛 JWTError（ExpiredSignatureError 是它的子类）
    type 不匹配      → 自己抛 JWTError
    """
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    if payload.get("type") != expected_type:
        raise JWTError("invalid token type")
    return payload
