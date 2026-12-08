"""
第五阶段 · 阶段项目 · Task 2 — schemas.py
Pydantic 请求 / 响应模型

Task 1 只有认证模型；Task 2 补上清单、成员、todo 的模型。
"""

from datetime import datetime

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


# ===== 清单 =====
class ListCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)


class ListRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    owner_id: int


# ===== 成员 =====
class MemberAdd(BaseModel):
    """邀请成员时按用户名邀请（不暴露用户 id 给前端猜）。"""
    username: str = Field(min_length=1, max_length=50)


class MemberRead(BaseModel):
    """成员响应：由路由手工拼（ListMember → user_id / username / joined_at）。"""
    user_id: int
    username: str
    joined_at: datetime


# ===== 待办 =====
class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    # 到期时间可空；前端传 ISO 8601（带时区），例如 "2026-12-05T10:00:00Z"
    due_at: datetime | None = None


class TodoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    list_id: int
    title: str
    done: bool
    due_at: datetime | None
    created_by: int


class TodoUpdate(BaseModel):
    """
    PATCH 全部可选。

    注意 due_at：没传 = 不动；传 null = 清空到期时间；
    配合路由里的 model_dump(exclude_unset=True) 区分这两种情况。
    """
    title: str | None = Field(default=None, min_length=1, max_length=200)
    done: bool | None = None
    due_at: datetime | None = None
