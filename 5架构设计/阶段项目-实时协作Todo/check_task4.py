"""
第五阶段 · 阶段项目 · Task 4 — 端到端检查

前提：
  1. tasks.py 的 TODO 1–3 已实现
  2. Redis 在跑
  3. Task 3 已完成（WS 推送链路可用）

运行: ../../.venv/bin/python check_task4.py
全部通过 = Task 4 完成 ✅

说明：用 task.apply() 在本地同步执行任务（eager），不需要启动 worker；
      但提醒事件仍然经过 Redis，所以能验证完整的「worker → Redis → API → WS」链路。
"""

import signal
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import bindparam, create_engine, select, text
from sqlalchemy.orm import Session

import config
import models
from celery_app import celery_app
from main import app
from tasks import scan_due_todos

engine = create_engine(config.DATABASE_URL)
errors = []


def check(name, cond, detail=""):
    if cond:
        print(f"✅ {name}")
    else:
        errors.append(f"{name} {detail}")


def auth(tok):
    return {"Authorization": f"Bearer {tok}"}


class WsTimeout(Exception):
    pass


def _on_alarm(signum, frame):
    raise WsTimeout()


signal.signal(signal.SIGALRM, _on_alarm)


def recv_json(ws, seconds=5):
    signal.alarm(seconds)
    try:
        return ws.receive_json()
    finally:
        signal.alarm(0)


def no_message(ws, seconds=1):
    signal.alarm(seconds)
    try:
        ws.receive_json()
        return False
    except WsTimeout:
        return True
    finally:
        signal.alarm(0)


# ============================================================
# Beat 配置检查
# ============================================================
schedules = celery_app.conf.beat_schedule
check("Beat 表里有 scan_due_todos",
      any(v["task"] == "tasks.scan_due_todos" for v in schedules.values()),
      f"实际 {schedules}")
check("扫描间隔是 60 秒",
      any(v["task"] == "tasks.scan_due_todos" and float(v["schedule"]) == 60.0
          for v in schedules.values()))


# ============================================================
# 准备数据 + 跑任务
# ============================================================
suffix = uuid4().hex[:6]
password = "12345678"
alice = None
list_id = None
past_id = None
done_id = None
future_id = None

with TestClient(app) as client:
    username = f"remind_{suffix}"
    r = client.post("/auth/register", json={"username": username, "password": password})
    if r.status_code != 201:
        errors.append(f"注册失败: {r.status_code} {r.text}")
    else:
        r = client.post("/auth/login", data={"username": username, "password": password})
        tok = r.json().get("access_token")
        me = client.get("/users/me", headers=auth(tok))
        alice = {"id": me.json()["id"], "username": username, "token": tok}

    if alice:
        r = client.post("/lists", json={"title": "提醒测试"}, headers=auth(alice["token"]))
        if r.status_code == 201:
            list_id = r.json()["id"]

    now = datetime.now(timezone.utc)

    if list_id:
        # 1. 已到点、未完成 → 应该提醒
        r = client.post(f"/lists/{list_id}/todos",
                        json={"title": "过期的", "due_at": (now - timedelta(minutes=1)).isoformat()},
                        headers=auth(alice["token"]))
        if r.status_code == 201:
            past_id = r.json()["id"]

        # 2. 已到点、已完成 → 不该提醒
        r = client.post(f"/lists/{list_id}/todos",
                        json={"title": "已完成", "due_at": (now - timedelta(minutes=1)).isoformat()},
                        headers=auth(alice["token"]))
        if r.status_code == 201:
            done_id = r.json()["id"]
            client.patch(f"/lists/{list_id}/todos/{done_id}",
                         json={"done": True}, headers=auth(alice["token"]))

        # 3. 还没到点 → 不该提醒
        r = client.post(f"/lists/{list_id}/todos",
                        json={"title": "明天", "due_at": (now + timedelta(hours=1)).isoformat()},
                        headers=auth(alice["token"]))
        if r.status_code == 201:
            future_id = r.json()["id"]

        check("三条 todo 就绪", all(x is not None for x in (past_id, done_id, future_id)),
              f"past={past_id} done={done_id} future={future_id}")

    # WS 在 todo 创建之后再连：不接收 created/updated 事件，只等 reminder
    if alice and list_id and past_id:
        with client.websocket_connect(
            f"/ws/lists/{list_id}?token={alice['token']}"
        ) as ws:

            # ---------- 第一次扫描 ----------
            result = scan_due_todos.apply()
            count = result.get()
            check("第一次扫描只提醒 1 条", count == 1, f"实际 {count!r}")

            try:
                event = recv_json(ws)
                check("收到 reminder 事件", event.get("type") == "reminder", f"实际 {event}")
                check("提醒的是过期的那条",
                      (event.get("todo") or {}).get("id") == past_id,
                      f"实际 {(event.get('todo') or {}).get('id')}")
                check("提醒事件带 list_id", event.get("list_id") == list_id)
            except WsTimeout:
                errors.append("等待 reminder 超时")

            # ---------- 第二次扫描：防重复 ----------
            count2 = scan_due_todos.apply().get()
            check("第二次扫描提醒 0 条（reminded 已置 true）", count2 == 0, f"实际 {count2!r}")
            check("不会重复推送", no_message(ws))

    # ---------- 数据库状态 ----------
    if past_id and done_id and future_id:
        db = Session(engine)
        try:
            rows = {
                t.id: t for t in db.scalars(
                    select(models.Todo).where(models.Todo.id.in_([past_id, done_id, future_id]))
                ).all()
            }
            check("过期未完成 → reminded=True",
                  rows[past_id].reminded is True)
            check("已完成 → reminded 仍为 False",
                  rows[done_id].reminded is False)
            check("没到点 → reminded 仍为 False",
                  rows[future_id].reminded is False)
        finally:
            db.close()

    # ---------- 清理 ----------
    if alice:
        db = Session(engine)
        try:
            stmt = text(
                "DELETE FROM todos WHERE created_by IN :ids OR list_id IN "
                "(SELECT id FROM todo_lists WHERE owner_id IN :ids)"
            ).bindparams(bindparam("ids", expanding=True))
            db.execute(stmt, {"ids": [alice["id"]]})

            stmt = text(
                "DELETE FROM list_members WHERE user_id IN :ids OR list_id IN "
                "(SELECT id FROM todo_lists WHERE owner_id IN :ids)"
            ).bindparams(bindparam("ids", expanding=True))
            db.execute(stmt, {"ids": [alice["id"]]})

            stmt = text("DELETE FROM todo_lists WHERE owner_id IN :ids").bindparams(
                bindparam("ids", expanding=True)
            )
            db.execute(stmt, {"ids": [alice["id"]]})

            stmt = text("DELETE FROM users WHERE id IN :ids").bindparams(
                bindparam("ids", expanding=True)
            )
            db.execute(stmt, {"ids": [alice["id"]]})
            db.commit()
        finally:
            db.close()

print()
if errors:
    print(f"有 {len(errors)} 个测试没通过：")
    for e in errors:
        print("  " + e)
else:
    print("🎉 全部通过！Task 4 = ✅")
