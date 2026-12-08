"""
第五阶段 · 阶段项目 · Task 2 — 端到端检查

前提：
  1. models.py 自测全绿（含 3 个索引）
  2. 已执行第二次 alembic upgrade head（索引已建）
  3. deps.py / routers/lists.py / routers/todos.py 的 TODO 都实现完

运行: ../../.venv/bin/python check_task2.py
全部通过 = Task 2 完成 ✅
"""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import bindparam, create_engine, inspect, text
from sqlalchemy.orm import Session

import config
import models
from main import app

# raise_server_exceptions=False：TODO 没实现时返回 500，让脚本继续跑完、把问题都列出来
client = TestClient(app, raise_server_exceptions=False)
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
# 0. 准备三个用户
# ============================================================
suffix = uuid4().hex[:6]
password = "12345678"
people = {}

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

list_id = None
list2_id = None
todo_id = None
todo2_id = None


# ============================================================
# 1. 创建清单 + 设计 A（owner 自己也是成员）
# ============================================================
if alice and bob and carol:
    r = client.post("/lists", json={"title": "买菜"}, headers=auth(alice["token"]))
    check("POST /lists → 201", r.status_code == 201, f"实际 {r.status_code} {r.text}")
    if r.status_code == 201:
        body = r.json()
        list_id = body.get("id")
        check("清单 owner_id = alice", body.get("owner_id") == alice["id"])
        check("清单 title = 买菜", body.get("title") == "买菜")

    r = client.get("/lists", headers=auth(alice["token"]))
    check("GET /lists：alice 能看到自己的清单",
          r.status_code == 200 and list_id in [x.get("id") for x in r.json()],
          f"实际 {r.status_code} {r.text}")

    if list_id:
        r = client.get(f"/lists/{list_id}/members", headers=auth(alice["token"]))
        check("设计 A：owner 自己也在成员表里",
              r.status_code == 200 and [m.get("username") for m in r.json()] == [alice["username"]],
              f"实际 {r.status_code} {r.text}")


# ============================================================
# 2. 非成员什么都看不到（404，不泄露清单存在）
# ============================================================
if alice and bob and list_id:
    r = client.get(f"/lists/{list_id}", headers=auth(bob["token"]))
    check("非成员 GET 清单 → 404", r.status_code == 404, f"实际 {r.status_code}")

    r = client.get("/lists", headers=auth(bob["token"]))
    check("非成员 GET /lists 看不到这张清单",
          r.status_code == 200 and list_id not in [x.get("id") for x in r.json()])

    r = client.post(f"/lists/{list_id}/todos", json={"title": "偷看"}, headers=auth(bob["token"]))
    check("非成员创建 todo → 404", r.status_code == 404, f"实际 {r.status_code}")


# ============================================================
# 3. owner 邀请成员
# ============================================================
if alice and bob and carol and list_id:
    r = client.post(f"/lists/{list_id}/members",
                    json={"username": bob["username"]}, headers=auth(alice["token"]))
    check("owner 邀请 bob → 201", r.status_code == 201, f"实际 {r.status_code} {r.text}")
    if r.status_code == 201:
        check("邀请响应带 user_id / username / joined_at",
              r.json().get("user_id") == bob["id"] and r.json().get("username") == bob["username"]
              and r.json().get("joined_at") is not None,
              f"实际 {r.json()}")

    r = client.post(f"/lists/{list_id}/members",
                    json={"username": bob["username"]}, headers=auth(alice["token"]))
    check("重复邀请 → 409", r.status_code == 409, f"实际 {r.status_code}")

    r = client.post(f"/lists/{list_id}/members",
                    json={"username": f"nobody_{suffix}"}, headers=auth(alice["token"]))
    check("邀请不存在的用户 → 404", r.status_code == 404, f"实际 {r.status_code}")

    # bob 现在是成员
    r = client.get("/lists", headers=auth(bob["token"]))
    check("bob 被邀请后能看到清单",
          r.status_code == 200 and list_id in [x.get("id") for x in r.json()],
          f"实际 {r.status_code} {r.text}")

    # 普通成员不能邀请别人
    r = client.post(f"/lists/{list_id}/members",
                    json={"username": carol["username"]}, headers=auth(bob["token"]))
    check("普通成员邀请别人 → 403", r.status_code == 403, f"实际 {r.status_code}")

    # 普通成员不能删清单
    r = client.delete(f"/lists/{list_id}", headers=auth(bob["token"]))
    check("普通成员删清单 → 403", r.status_code == 403, f"实际 {r.status_code}")

    # owner 不能被移除
    r = client.delete(f"/lists/{list_id}/members/{alice['id']}", headers=auth(alice["token"]))
    check("owner 移除自己 → 400", r.status_code == 400, f"实际 {r.status_code}")


# ============================================================
# 4. todo CRUD + 共享
# ============================================================
if alice and bob and carol and list_id:
    due = (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat()
    r = client.post(f"/lists/{list_id}/todos",
                    json={"title": "买牛奶", "due_at": due}, headers=auth(bob["token"]))
    check("成员 bob 创建 todo → 201", r.status_code == 201, f"实际 {r.status_code} {r.text}")
    if r.status_code == 201:
        body = r.json()
        todo_id = body.get("id")
        check("created_by = bob（不是清单 owner）", body.get("created_by") == bob["id"],
              f"实际 {body.get('created_by')}，bob={bob['id']}")
        check("list_id 正确", body.get("list_id") == list_id)
        check("due_at 已保存", body.get("due_at") is not None)

    r = client.get(f"/lists/{list_id}/todos", headers=auth(alice["token"]))
    check("owner alice 能看到 bob 创建的 todo",
          r.status_code == 200 and todo_id in [t.get("id") for t in r.json()],
          f"实际 {r.status_code} {r.text}")

    r = client.get(f"/lists/{list_id}/todos?done=false", headers=auth(alice["token"]))
    check("?done=false 过滤生效（False 也要当真条件）",
          r.status_code == 200 and len(r.json()) == 1, f"实际 {r.status_code} {r.text}")

    r = client.get(f"/lists/{list_id}/todos?done=true", headers=auth(alice["token"]))
    check("?done=true 过滤生效", r.status_code == 200 and r.json() == [],
          f"实际 {r.status_code} {r.text}")

    # 非成员看不到 todos
    r = client.get(f"/lists/{list_id}/todos", headers=auth(carol["token"]))
    check("非成员 GET todos → 404", r.status_code == 404, f"实际 {r.status_code}")

    # 勾完成
    r = client.patch(f"/lists/{list_id}/todos/{todo_id}",
                     json={"done": True}, headers=auth(bob["token"]))
    check("PATCH done=true → 200 且已生效",
          r.status_code == 200 and r.json().get("done") is True,
          f"实际 {r.status_code} {r.text}")

    r = client.get(f"/lists/{list_id}/todos?done=true", headers=auth(alice["token"]))
    check("完成后 ?done=true 能查到", r.status_code == 200 and len(r.json()) == 1)

    # PATCH 只传 title 时 done 不应被重置
    r = client.patch(f"/lists/{list_id}/todos/{todo_id}",
                     json={"title": "买很多牛奶"}, headers=auth(alice["token"]))
    check("PATCH 只改 title，done 保持 True",
          r.status_code == 200 and r.json().get("title") == "买很多牛奶" and r.json().get("done") is True,
          f"实际 {r.status_code} {r.text}")

    # 清空 due_at：传 null
    r = client.patch(f"/lists/{list_id}/todos/{todo_id}",
                     json={"due_at": None}, headers=auth(alice["token"]))
    check("PATCH due_at=null 能清空", r.status_code == 200 and r.json().get("due_at") is None,
          f"实际 {r.status_code} {r.text}")


# ============================================================
# 5. IDOR：跨清单的 todo id 不能操作
# ============================================================
if alice and bob and list_id:
    r = client.post("/lists", json={"title": "另一张清单"}, headers=auth(alice["token"]))
    if r.status_code == 201:
        list2_id = r.json().get("id")
    r = client.post(f"/lists/{list2_id}/todos", json={"title": "另一张清单的 todo"},
                    headers=auth(alice["token"]))
    if r.status_code == 201:
        todo2_id = r.json().get("id")

    if todo2_id:
        # bob 是 list1 的成员，用 list1 的路径去操作 list2 的 todo → 必须 404
        r = client.patch(f"/lists/{list_id}/todos/{todo2_id}",
                         json={"title": "越权"}, headers=auth(bob["token"]))
        check("跨清单操作 todo → 404（IDOR 防御）", r.status_code == 404, f"实际 {r.status_code}")


# ============================================================
# 6. 邀请 carol → 协作可见
# ============================================================
if alice and carol and list_id:
    r = client.post(f"/lists/{list_id}/members",
                    json={"username": carol["username"]}, headers=auth(alice["token"]))
    check("owner 邀请 carol → 201", r.status_code == 201, f"实际 {r.status_code} {r.text}")

    r = client.get(f"/lists/{list_id}/todos", headers=auth(carol["token"]))
    check("carol 能看到清单里的 todo",
          r.status_code == 200 and len(r.json()) >= 1, f"实际 {r.status_code} {r.text}")

    # carol 删 todo
    if todo_id:
        r = client.delete(f"/lists/{list_id}/todos/{todo_id}", headers=auth(carol["token"]))
        check("成员 carol 删 todo → 204", r.status_code == 204, f"实际 {r.status_code} {r.text}")
        r = client.get(f"/lists/{list_id}/todos", headers=auth(alice["token"]))
        check("删除后列表里没有这条",
              r.status_code == 200 and all(t.get("id") != todo_id for t in r.json()),
              f"实际 {r.status_code} {r.text}")

    # owner 移除普通成员 → 204，之后对方看不到清单
    r = client.delete(f"/lists/{list_id}/members/{carol['id']}", headers=auth(alice["token"]))
    check("owner 移除普通成员 → 204", r.status_code == 204, f"实际 {r.status_code} {r.text}")
    r = client.get(f"/lists/{list_id}", headers=auth(carol["token"]))
    check("被移除后访问清单 → 404", r.status_code == 404, f"实际 {r.status_code}")


# ============================================================
# 7. 索引（学习项 24）
# ============================================================
insp = inspect(engine)
todo_indexes = {ix["name"] for ix in insp.get_indexes("todos")}
member_indexes = {ix["name"] for ix in insp.get_indexes("list_members")}

check("todos 有 ix_todos_list_id", "ix_todos_list_id" in todo_indexes, f"实际 {sorted(todo_indexes)}")
check("todos 有 ix_todos_due_at_pending", "ix_todos_due_at_pending" in todo_indexes,
      f"实际 {sorted(todo_indexes)}")
check("list_members 有 ix_list_members_user_id", "ix_list_members_user_id" in member_indexes,
      f"实际 {sorted(member_indexes)}")

with engine.connect() as conn:
    indexdef = conn.execute(
        text("SELECT indexdef FROM pg_indexes WHERE indexname = 'ix_todos_due_at_pending'")
    ).scalar()
check("到期索引是部分索引（indexdef 带 WHERE）",
      indexdef is not None and "WHERE" in indexdef,
      f"实际 {indexdef!r}")


# ============================================================
# 8. 删清单（owner）→ cascade
# ============================================================
if alice and bob and list_id:
    r = client.delete(f"/lists/{list_id}", headers=auth(alice["token"]))
    check("owner 删清单 → 204", r.status_code == 204, f"实际 {r.status_code} {r.text}")

    r = client.get(f"/lists/{list_id}", headers=auth(bob["token"]))
    check("清单删除后成员访问 → 404", r.status_code == 404, f"实际 {r.status_code}")

    with engine.connect() as conn:
        left = conn.execute(
            text("SELECT count(*) FROM list_members WHERE list_id = :lid"), {"lid": list_id}
        ).scalar()
        left_todos = conn.execute(
            text("SELECT count(*) FROM todos WHERE list_id = :lid"), {"lid": list_id}
        ).scalar()
    check("删清单后成员行被 cascade 删除", left == 0, f"还剩 {left} 行")
    check("删清单后 todo 被 cascade 删除", left_todos == 0, f"还剩 {left_todos} 行")


# ============================================================
# 9. 清理测试数据（按外键顺序）
# ============================================================
ids = [p["id"] for p in people.values() if p]
if ids:
    db = Session(engine)
    try:
        stmt = text(
            "DELETE FROM todos "
            "WHERE created_by IN :ids OR list_id IN "
            "(SELECT id FROM todo_lists WHERE owner_id IN :ids)"
        ).bindparams(bindparam("ids", expanding=True))
        db.execute(stmt, {"ids": ids})

        stmt = text(
            "DELETE FROM list_members "
            "WHERE user_id IN :ids OR list_id IN "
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
    print("🎉 全部通过！Task 2 = ✅")
