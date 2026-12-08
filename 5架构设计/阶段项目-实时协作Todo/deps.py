"""
第五阶段 · 阶段项目 · Task 1/2 — deps.py
FastAPI 依赖 + 清单权限判断

依赖方向：routers/* → deps.py → security.py / database.py / models.py
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select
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


# ============================================================
# Task 2：清单权限的两个公共函数
#
# 为什么放 deps.py：routers/lists.py 和 routers/todos.py 都要用，
# 放任何一个 router 里都会让 router 互相 import。
# ============================================================

def get_member_list(
    list_id: int,
    current_user: models.User,
    db: Session,
) -> models.TodoList:
    """
    查「我作为成员能访问的清单」，查不到 → 404。

    注意 404 的两个含义合并在一起：
      - 清单根本不存在
      - 清单存在，但我不是成员
    对外统一说「list not found」，不告诉攻击者清单是否存在。

    TODO 1：
      1. 写一条查询：TodoList join ListMember，条件是
           TodoList.id == list_id
           ListMember.user_id == current_user.id
         提示 join 写法：.join(models.ListMember, models.ListMember.list_id == models.TodoList.id)
      2. db.scalar(stmt) 拿到结果
      3. None → raise HTTPException(status.HTTP_404_NOT_FOUND, detail="list not found")
      4. 否则 return 它
    """
    stmt = (
        select(models.TodoList)
        .join(models.ListMember, models.ListMember.list_id == models.TodoList.id)
        .where(
            models.TodoList.id == list_id,
            models.ListMember.user_id == current_user.id,
        )
    )
    todo_list = db.scalar(stmt)
    if todo_list is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="list not found")
    return todo_list


def get_owner_list(
    list_id: int,
    current_user: models.User,
    db: Session,
) -> models.TodoList:
    """
    管理员操作（邀请/移除成员、删清单）用。

    TODO 2：
      1. 先调用 get_member_list(list_id, current_user, db)
         —— 不是成员的话这里已经 404 了
      2. 判断 todo_list.owner_id != current_user.id
         → raise HTTPException(status.HTTP_403_FORBIDDEN, detail="only the owner can do this")
      3. return todo_list

    为什么这里用 403 而不是 404：调用者已经是成员，知道清单存在，
    403 的意思是「你认识这扇门，但没有这把钥匙」。
    """
    todo_list = get_member_list(list_id, current_user, db)
    if todo_list.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="only the owner can do this"
        )
    return todo_list
