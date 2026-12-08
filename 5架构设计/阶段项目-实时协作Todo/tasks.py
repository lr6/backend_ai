"""
第五阶段 · 阶段项目 · Task 4 — tasks.py
到期提醒任务

由 Celery Beat 每 60 秒投递一次；在 **worker 进程**里执行。

worker 拿不到 API 进程里的 WebSocket 连接对象，
所以提醒只能 publish_event 到 Redis，由 API 进程的监听任务转发给 WS。

实现完运行: ../../.venv/bin/python check_task4.py
全部通过 = Task 4 完成 ✅
"""

from datetime import datetime, timezone

from sqlalchemy import select

import events
import models
from celery_app import celery_app
from database import SessionLocal
from schemas import TodoRead


@celery_app.task
def scan_due_todos() -> int:
    """
    TODO 1–3：扫描到期 todo → 标记 → 推送提醒

    步骤：
      1. 开 Session：db = SessionLocal()
         now = datetime.now(timezone.utc)
         查询（四个条件缺一不可）：
           select(models.Todo).where(
               models.Todo.done.is_(False),        # 已完成的不用提醒
               models.Todo.reminded.is_(False),    # 已经提醒过的不重复提醒
               models.Todo.due_at.isnot(None),     # 没有到期时间的不提醒
               models.Todo.due_at <= now,          # 已经到点（或过期）
           )
         todos = db.scalars(stmt).all()

      2. 先标记、再提交：
         对每条 todo：todo.reminded = True
         把 (list_id, TodoRead 转成的 JSON dict) 先攒进一个列表
         db.commit()
         —— 必须先 commit，再发事件：客户端收到提醒时，库里已经是「已提醒」状态，
            下一次扫描不会重复发。

      3. 提交之后逐条推送：
           events.publish_event(list_id, {"type": "reminder", "todo": <dict>})
         return 提醒的条数（方便测试和日志）

      finally: db.close()

    提示：TodoRead 转 dict 和 HTTP 路由里一样：
        TodoRead.model_validate(todo).model_dump(mode="json")
    """

    now = datetime.now(timezone.utc)
    db = SessionLocal()
    stmt = select(models.Todo).where(
        models.Todo.done.is_(False),
        models.Todo.reminded.is_(False),
        models.Todo.due_at.isnot(None),
        models.Todo.due_at <= now
    )
    try:
        todos = db.scalars(stmt).all()

        payloads = []
        for todo in todos:
            todo.reminded = True
            payloads.append((
                todo.list_id,
                TodoRead.model_validate(todo).model_dump(mode="json"),
            ))

        db.commit()

        for list_id, data in payloads:
            events.publish_event(list_id, {
                "type": "reminder",
                "todo": data,
            })
        return len(payloads)
    finally:
        db.close()


