"""
第五阶段 · 阶段项目 · Task 2 — routers/lists.py
清单 + 成员接口

权限规则（本项目约定）：
    普通成员：看清单、看成员、读写 todos
    只有 owner：邀请/移除成员、删清单

实现完运行: ../../.venv/bin/python check_task2.py
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from deps import get_current_user, get_member_list, get_owner_list

router = APIRouter(prefix="/lists", tags=["lists"])


# ===== POST /lists =====
@router.post("", response_model=schemas.ListRead, status_code=status.HTTP_201_CREATED)
def create_list(
    payload: schemas.ListCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 3：创建清单。

    步骤：
      1. 造清单对象：models.TodoList(title=payload.title, owner_id=current_user.id)
      2. db.add(todo_list)
      3. db.flush()
         —— flush 把 INSERT 发出去，拿到 todo_list.id，但还没 commit。
            后面的成员行需要 list_id，所以必须先 flush。
      4. 设计 A：把 owner 自己也写进成员表
           models.ListMember(list_id=todo_list.id, user_id=current_user.id)
         db.add(...)
      5. db.commit() / db.refresh(todo_list) / return todo_list
    """
    todo_list = models.TodoList(title=payload.title, owner_id=current_user.id)
    db.add(todo_list)
    db.flush()
    member = models.ListMember(list_id=todo_list.id, user_id=current_user.id)
    db.add(member)
    db.commit()
    db.refresh(todo_list)
    return todo_list
# ===== GET /lists =====
@router.get("", response_model=list[schemas.ListRead])
def my_lists(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 4：我参与的所有清单（自己建的 + 被邀请的）。

    设计 A 的红利：owner 也在 list_members 里，所以只需查成员表：
      1. select(models.TodoList)
           .join(models.ListMember, models.ListMember.list_id == models.TodoList.id)
           .where(models.ListMember.user_id == current_user.id)
      2. return db.scalars(stmt).all()
    """
    stmt = (
        select(models.TodoList)
        .join(models.ListMember, models.ListMember.list_id == models.TodoList.id)
        .where(models.ListMember.user_id == current_user.id)
    )
    return db.scalars(stmt).all()


# ===== GET /lists/{list_id} =====
@router.get("/{list_id}", response_model=schemas.ListRead)
def get_list(
    list_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 5：成员才能看，不是成员 → 404。

    一行：return get_member_list(list_id, current_user, db)
    """
    return get_member_list(list_id, current_user, db)

# ===== DELETE /lists/{list_id} =====
@router.delete("/{list_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_list(
    list_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 6：只有 owner 能删，删完成员和 todo 一起没（cascade）。

    步骤：
      1. todo_list = get_owner_list(list_id, current_user, db)
      2. db.delete(todo_list)
      3. db.commit()
      4. return None（204 不能有 body）
    """
    todo_list = get_owner_list(list_id, current_user, db)
    db.delete(todo_list)
    db.commit()
    return None

# ===== GET /lists/{list_id}/members =====
@router.get("/{list_id}/members", response_model=list[schemas.MemberRead])
def list_members(
    list_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 7：成员列表（成员都能看）。

    步骤：
      1. get_member_list(list_id, current_user, db) —— 先鉴权
      2. members = db.scalars(
             select(models.ListMember).where(models.ListMember.list_id == list_id)
         ).all()
      3. 逐个转成 schemas.MemberRead：
           schemas.MemberRead(
               user_id=m.user_id,
               username=m.user.username,   # 这里会 lazy load 触发 SQL
               joined_at=m.joined_at,
           )
    返回 list[MemberRead]。

    提示：m.user 是 relationship，成员少的时候这样写没问题；
    成员很多时要考虑 selectinload（学习项 10）。
    """
    get_member_list(list_id, current_user, db)
    members = db.scalars(
        select(models.ListMember).where(models.ListMember.list_id == list_id)
    ).all()
    return [
        schemas.MemberRead(
            user_id=m.user_id,
            username=m.user.username,   # 这里会 lazy load 触发 SQL
            joined_at=m.joined_at,
        )
        for m in members
    ]


# ===== POST /lists/{list_id}/members =====
@router.post("/{list_id}/members", response_model=schemas.MemberRead, status_code=status.HTTP_201_CREATED)
def add_member(
    list_id: int,
    payload: schemas.MemberAdd,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 8：owner 按用户名邀请成员。

    步骤：
      1. get_owner_list(list_id, current_user, db) —— 非成员 404，成员非 owner 403
      2. 按用户名查用户：
           db.scalar(select(models.User).where(models.User.username == payload.username))
         找不到 → raise HTTPException(404, "user not found")
      3. 已经是成员了吗？查 ListMember：
           db.get(models.ListMember, (list_id, user.id))
         ⚠️ 联合主键的 db.get 传 tuple：(list_id, user_id)
         已存在 → raise HTTPException(409, "already a member")
      4. 插入 ListMember → db.add → db.commit → db.refresh(member)
      5. 返回 schemas.MemberRead(user_id=..., username=user.username, joined_at=member.joined_at)
    """
    get_owner_list(list_id, current_user, db)
    user = db.scalar(select(models.User).where(models.User.username == payload.username))
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "user not found")
    member = db.get(models.ListMember, (list_id, user.id))
    if member is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "already a member")
    member = models.ListMember(list_id=list_id, user_id=user.id)
    db.add(member)
    db.commit()
    db.refresh(member)
    return schemas.MemberRead(user_id=user.id, username=user.username, joined_at=member.joined_at)

# ===== DELETE /lists/{list_id}/members/{user_id} =====
@router.delete("/{list_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(
    list_id: int,
    user_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 9：owner 移除成员。

    步骤：
      1. todo_list = get_owner_list(list_id, current_user, db)
         —— 注意这里要拿返回值，用它的 owner_id 做下面的判断
      2. user_id == todo_list.owner_id → raise HTTPException(400, "cannot remove the owner")
         （owner 不能被踢，否则清单没有管理员）
      3. member = db.get(models.ListMember, (list_id, user_id))
         没找到 → raise HTTPException(404, "member not found")
      4. db.delete(member) / db.commit() / return None
    """
    todo_list = get_owner_list(list_id, current_user, db)
    if user_id == todo_list.owner_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "cannot remove the owner")
    member = db.get(models.ListMember, (list_id, user_id))
    if member is None:
        raise HTTPException(404, "member not found")
    db.delete(member)
    db.commit()
    return None