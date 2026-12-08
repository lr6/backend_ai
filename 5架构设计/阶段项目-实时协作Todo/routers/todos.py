"""
第五阶段 · 阶段项目 · Task 2 — routers/todos.py
Todo CRUD（挂在清单下面：/lists/{list_id}/todos）

为什么嵌套在清单下：权限是「我是不是这个清单的成员」，
list_id 必须出现在路径里，每个请求先过 get_member_list。

实现完运行: ../../.venv/bin/python check_task2.py
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

import events
import models
import schemas
from database import get_db
from deps import get_current_user, get_member_list

router = APIRouter(prefix="/lists/{list_id}/todos", tags=["todos"])


def _get_todo(list_id: int, todo_id: int, db: Session) -> models.Todo:
    """
    查「这个清单里的这条 todo」。

    TODO 10：实现它

      1. 查询：select(models.Todo).where(
             models.Todo.id == todo_id,
             models.Todo.list_id == list_id,
         )
         db.scalar(...)
      2. None → raise HTTPException(status.HTTP_404_NOT_FOUND, detail="todo not found")
      3. return todo

    为什么必须带 list_id：如果只按 id 查，成员就能通过
    /lists/{自己的清单}/todos/{别人清单的 todo id} 越权操作 —— 这就是 IDOR。
    """
    stmt = select(models.Todo).where(
        models.Todo.id == todo_id,
        models.Todo.list_id == list_id
    )
    todo = db.scalar(stmt)
    if todo is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="todo not found")
    return todo


# ===== POST /lists/{list_id}/todos =====
@router.post("", response_model=schemas.TodoRead, status_code=status.HTTP_201_CREATED)
def create_todo(
    list_id: int,
    payload: schemas.TodoCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 11：成员创建 todo。

    步骤：
      1. get_member_list(list_id, current_user, db)
      2. todo = models.Todo(
             list_id=list_id,
             title=payload.title,
             due_at=payload.due_at,
             created_by=current_user.id,   # 身份来自 token，不是 body
         )
      3. add / commit / refresh / return
    """
    get_member_list(list_id, current_user, db)
    todo = models.Todo(
        list_id=list_id,
        title=payload.title,
        due_at=payload.due_at,
        created_by=current_user.id,   # 身份来自 token，不是 body
    )
    db.add(todo)
    db.commit()
    db.refresh(todo)

    events.publish_event(list_id, {
        "type": "todo.created",
        "todo": schemas.TodoRead.model_validate(todo).model_dump(mode="json"),
    })

    return todo



# ===== GET /lists/{list_id}/todos =====
@router.get("", response_model=list[schemas.TodoRead])
def list_todos(
    list_id: int,
    done: bool | None = Query(default=None),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 12：成员看清单里的 todos，支持 ?done=true/false 过滤。

    步骤：
      1. get_member_list(list_id, current_user, db)
      2. stmt = select(models.Todo).where(models.Todo.list_id == list_id)
      3. 如果 done 不是 None：stmt = stmt.where(models.Todo.done == done)
         ⚠️ 用 `done is not None` 判断，不能写 `if done:`
            —— False 是合法筛选条件，但它 falsy
      4. 加 .order_by(models.Todo.id)
      5. return db.scalars(stmt).all()
    """
    get_member_list(list_id, current_user, db)
    stmt = select(models.Todo).where(models.Todo.list_id == list_id)
    if done is not None:
        stmt = stmt.where(models.Todo.done == done)
    stmt = stmt.order_by(models.Todo.id)
    return db.scalars(stmt).all()



# ===== PATCH /lists/{list_id}/todos/{todo_id} =====
@router.patch("/{todo_id}", response_model=schemas.TodoRead)
def update_todo(
    list_id: int,
    todo_id: int,
    payload: schemas.TodoUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 13：成员改 todo（改标题 / 勾完成 / 改到期时间）。

    步骤：
      1. get_member_list(list_id, current_user, db) —— 先确认是成员
      2. todo = _get_todo(list_id, todo_id, db)     —— 再确认 todo 属于这个清单
      3. data = payload.model_dump(exclude_unset=True)
      4. for key, val in data.items(): setattr(todo, key, val)
      5. commit / refresh / return

    exclude_unset 的意义：只更新客户端真的传了的字段。
    due_at 传 null 也会进 data（表示「清空到期时间」），
    这和「没传」是不一样的意思。
    """
    get_member_list(list_id, current_user, db)
    todo = _get_todo(list_id, todo_id, db)
    data = payload.model_dump(exclude_unset=True)
    for key, val in data.items():
        setattr(todo, key, val)
    db.commit()
    db.refresh(todo)

    events.publish_event(list_id, {
        "type": "todo.updated",
        "todo": schemas.TodoRead.model_validate(todo).model_dump(mode="json"),
    })

    return todo



# ===== DELETE /lists/{list_id}/todos/{todo_id} =====
@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(
    list_id: int,
    todo_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    TODO 14：成员删 todo。

    步骤：
      1. get_member_list
      2. todo = _get_todo
      3. db.delete(todo) / commit / return None
    """
    get_member_list(list_id, current_user, db)
    todo = _get_todo(list_id, todo_id, db)
    db.delete(todo)
    db.commit()

    events.publish_event(list_id, {
        "type": "todo.deleted",
        "todo_id": todo_id,
    })
    return None
