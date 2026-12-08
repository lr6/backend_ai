"""
第五阶段 · 阶段项目 · Task 3 — 端到端检查

前提：
  1. ws.py 的 TODO 1–4 已实现
  2. routers/todos.py 的 TODO 5–7（广播）已实现
  3. Redis 在跑（redis-cli ping → PONG）

运行: ../../.venv/bin/python check_task3.py
全部通过 = Task 3 完成 ✅

说明：TestClient 必须用 with（触发 lifespan，启动 Redis 监听任务）；
      WebSocket 接收用 signal.alarm 加超时，防止卡死。
"""

import signal
from uuid import uuid4

from fastapi import WebSocketDisconnect
from fastapi.testclient import TestClient
from sqlalchemy import bindparam, create_engine, text
from sqlalchemy.orm import Session

import config
from main import app

engine = create_engine(config.DATABASE_URL)
errors = []


def check(name, cond, detail=""):
    if cond:
        print(f"✅ {name}")
    else:
        errors.append(f"{name} {detail}")


def auth(tok):
    return {"Authorization": f"Bearer {tok}"}


# ============================================================
# WebSocket 接收超时
# ============================================================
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
    """在 seconds 内没收到消息 → True（用来测房间隔离）。"""
    signal.alarm(seconds)
    try:
        ws.receive_json()
        return False
    except WsTimeout:
        return True
    finally:
        signal.alarm(0)


# ============================================================
# 准备数据：alice 建清单、邀请 bob；另建一张清单做隔离测试
# ============================================================
suffix = uuid4().hex[:6]
password = "12345678"
people = {}
list_id = None
list2_id = None

with TestClient(app) as client:
    for name in ("alice", "bob", "carol"):
        username = f"{name}_{suffix}"
        r = client.post("/auth/register", json={"username": username, "password": password})
        if r.status_code != 201:
            errors.append(f"注册 {name} 失败: {r.status_code} {r.text}")
            continue
        r = client.post("/auth/login", data={"username": username, "password": password})
        if r.status_code != 200:
            errors.append(f"登录 {name} 失败: {r.status_code} {r.text}")
            continue
        people[name] = {
            "id": client.get("/users/me", headers=auth(r.json()["access_token"])).json()["id"],
            "username": username,
            "token": r.json()["access_token"],
        }

    check("三个测试用户就绪", len(people) == 3, f"实际 {list(people)}")

    alice = people.get("alice")
    bob = people.get("bob")
    carol = people.get("carol")

    if alice and bob:
        r = client.post("/lists", json={"title": "实时协作"}, headers=auth(alice["token"]))
        if r.status_code == 201:
            list_id = r.json()["id"]
        r = client.post(f"/lists/{list_id}/members",
                        json={"username": bob["username"]}, headers=auth(alice["token"]))
        check("bob 被邀请进清单", r.status_code == 201, f"实际 {r.status_code} {r.text}")

        # 第二张清单，只给 alice，用来验证房间隔离
        r = client.post("/lists", json={"title": "另一张"}, headers=auth(alice["token"]))
        if r.status_code == 201:
            list2_id = r.json()["id"]

    # ========================================================
    # 实时广播：alice / bob 同房间，alice 的第二个连接在另一房间
    # ========================================================
    if alice and bob and list_id and list2_id:
        ws_base1 = f"/ws/lists/{list_id}?token={alice['token']}"
        ws_bob = f"/ws/lists/{list_id}?token={bob['token']}"
        ws_other = f"/ws/lists/{list2_id}?token={alice['token']}"

        with client.websocket_connect(ws_base1) as ws_a, \
                client.websocket_connect(ws_bob) as ws_b, \
                client.websocket_connect(ws_other) as ws_c:

            # ---------- 创建 todo ----------
            r = client.post(f"/lists/{list_id}/todos",
                            json={"title": "买牛奶"}, headers=auth(alice["token"]))
            check("HTTP 创建 todo → 201", r.status_code == 201, f"实际 {r.status_code} {r.text}")
            todo_id = r.json().get("id") if r.status_code == 201 else None

            if todo_id is not None:
                try:
                    ev_a = recv_json(ws_a)
                    ev_b = recv_json(ws_b)
                    check("alice 收到 todo.created", ev_a.get("type") == "todo.created",
                          f"实际 {ev_a}")
                    check("事件里 list_id 正确", ev_a.get("list_id") == list_id,
                          f"实际 {ev_a.get('list_id')}")
                    check("事件里 todo.id 正确",
                          (ev_a.get("todo") or {}).get("id") == todo_id,
                          f"实际 {(ev_a.get('todo') or {}).get('id')}")
                    check("bob 收到同一条 todo.created", ev_b.get("type") == "todo.created",
                          f"实际 {ev_b}")
                    check("房间隔离：另一张清单的连接收不到", no_message(ws_c))
                except WsTimeout:
                    errors.append("等待 todo.created 超时 —— Redis 监听任务没跑起来？")
                    todo_id = None

            # ---------- 更新 todo ----------
            if todo_id is not None:
                r = client.patch(f"/lists/{list_id}/todos/{todo_id}",
                                 json={"done": True}, headers=auth(bob["token"]))
                check("HTTP 更新 todo → 200", r.status_code == 200, f"实际 {r.status_code}")
                try:
                    ev_a = recv_json(ws_a)
                    ev_b = recv_json(ws_b)
                    check("alice 收到 todo.updated",
                          ev_a.get("type") == "todo.updated"
                          and (ev_a.get("todo") or {}).get("done") is True,
                          f"实际 {ev_a}")
                    check("bob 收到 todo.updated", ev_b.get("type") == "todo.updated",
                          f"实际 {ev_b}")
                except WsTimeout:
                    errors.append("等待 todo.updated 超时")

            # ---------- 删除 todo ----------
            if todo_id is not None:
                r = client.delete(f"/lists/{list_id}/todos/{todo_id}",
                                  headers=auth(alice["token"]))
                check("HTTP 删除 todo → 204", r.status_code == 204, f"实际 {r.status_code}")
                try:
                    ev_a = recv_json(ws_a)
                    ev_b = recv_json(ws_b)
                    check("alice 收到 todo.deleted",
                          ev_a.get("type") == "todo.deleted" and ev_a.get("todo_id") == todo_id,
                          f"实际 {ev_a}")
                    check("bob 收到 todo.deleted", ev_b.get("type") == "todo.deleted",
                          f"实际 {ev_b}")
                except WsTimeout:
                    errors.append("等待 todo.deleted 超时")

            # ---------- ping / pong ----------
            ws_a.send_json({"type": "ping"})
            check("客户端 ping → pong", recv_json(ws_a) == {"type": "pong"})

        # ====================================================
        # 鉴权失败：错误 token / 非成员
        # ====================================================
        with client.websocket_connect(f"/ws/lists/{list_id}?token=bad-token") as ws:
            try:
                ws.receive_json()
                check("错误 token → 连接被关闭", False, "居然收到了消息")
            except WebSocketDisconnect as e:
                check("错误 token → 关闭码 1008", e.code == 1008, f"实际 {e.code}")

        if carol:
            with client.websocket_connect(f"/ws/lists/{list_id}?token={carol['token']}") as ws:
                try:
                    ws.receive_json()
                    check("非成员 → 连接被关闭", False, "居然收到了消息")
                except WebSocketDisconnect as e:
                    check("非成员 → 关闭码 1008", e.code == 1008, f"实际 {e.code}")

    # ========================================================
    # 清理测试数据（按外键顺序）
    # ========================================================
    ids = [p["id"] for p in people.values()]
    if ids:
        db = Session(engine)
        try:
            stmt = text(
                "DELETE FROM todos WHERE created_by IN :ids OR list_id IN "
                "(SELECT id FROM todo_lists WHERE owner_id IN :ids)"
            ).bindparams(bindparam("ids", expanding=True))
            db.execute(stmt, {"ids": ids})

            stmt = text(
                "DELETE FROM list_members WHERE user_id IN :ids OR list_id IN "
                "(SELECT id FROM todo_lists WHERE owner_id IN :ids)"
            ).bindparams(bindparam("ids", expanding=True))
            db.execute(stmt, {"ids": ids})

            stmt = text("DELETE FROM todo_lists WHERE owner_id IN :ids").bindparams(
                bindparam("ids", expanding=True)
            )
            db.execute(stmt, {"ids": ids})

            stmt = text("DELETE FROM users WHERE id IN :ids").bindparams(
                bindparam("ids", expanding=True)
            )
            db.execute(stmt, {"ids": ids})
            db.commit()
        finally:
            db.close()

print()
if errors:
    print(f"有 {len(errors)} 个测试没通过：")
    for e in errors:
        print("  " + e)
else:
    print("🎉 全部通过！Task 3 = ✅")
