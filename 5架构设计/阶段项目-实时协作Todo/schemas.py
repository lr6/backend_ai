"""
第五阶段 · 阶段项目 · Task 1 — schemas.py
Pydantic 请求 / 响应模型

Task 1 只需要认证相关的模型。
清单 / 成员 / todo 的 schema 在 Task 2 补充。
"""

from pydantic import BaseModel, ConfigDict, Field


# ===== 用户 =====
class UserCreate(BaseModel):
    """注册请求。密码 8~72：下限太短没安全性，上限是 bcrypt 的处理上限。"""
    username: str = Field(min_length=1, max_length=50)
    email: str | None = None
    password: str = Field(min_length=8, max_length=72)


class UserRead(BaseModel):
    """用户响应（白名单：没有 password_hash）。"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str | None


# ===== 认证 =====
class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str
