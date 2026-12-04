"""
第五阶段 · 阶段项目 · Task 1 — 端到端检查

前提：
  1. models.py 自测全绿
  2. 已经执行过 alembic upgrade head（四张表已建好）

运行: ../../.venv/bin/python check_task1.py
全部通过 = Task 1 完成 ✅
"""

from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete, inspect
from sqlalchemy.orm import Session

import config
import models
from main import app

errors = []


def check(name, cond, detail=""):
    if cond:
        print(f"✅ {name}")
    else:
        errors.append(f"{name} {detail}")


# ---------- 1. 配置 ----------
check("DATABASE_URL 指向 collab_todo_db",
      config.DATABASE_URL.endswith("/collab_todo_db"),
      f"实际 {config.DATABASE_URL!r}")

# ---------- 2. 数据库与表结构 ----------
engine = create_engine(config.DATABASE_URL)
db_tables = set(inspect(engine).get_table_names())

for name in ("users", "todo_lists", "list_members", "todos"):
    check(f"数据库里有表 {name}", name in db_tables,
          "（跑过 alembic upgrade head 了吗？）")
check("数据库里有 alembic_version（迁移已应用）", "alembic_version" in db_tables)

# 模型和迁移是否一致（模型里有、库里没有 = 忘了升级）
model_tables = {"users", "todo_lists", "list_members", "todos"}
check("模型四张表都已迁移到数据库",
      model_tables <= db_tables,
      f"数据库缺: {sorted(model_tables - db_tables)}")

# ---------- 3. 认证流程 ----------
client = TestClient(app)
username = f"collab_{uuid4().hex[:8]}"
password = "12345678"
user_id = None
tokens = None


def bearer(tok):
    return {"Authorization": f"Bearer {tok}"}


# 注册
r = client.post("/auth/register", json={"username": username, "password": password})
check("POST /auth/register → 201", r.status_code == 201, f"实际 {r.status_code} {r.text}")
if r.status_code == 201:
    user_id = r.json().get("id")
    check("注册返回 id", isinstance(user_id, int))
    check("注册响应不泄露密码", "password" not in r.json() and "password_hash" not in r.json())

# 重复注册
r = client.post("/auth/register", json={"username": username, "password": password})
check("重复用户名 → 409", r.status_code == 409, f"实际 {r.status_code}")

# 登录
r = client.post("/auth/login", data={"username": username, "password": password})
check("POST /auth/login → 200", r.status_code == 200, f"实际 {r.status_code} {r.text}")
if r.status_code == 200:
    tokens = r.json()
    check("登录返回 access / refresh",
          isinstance(tokens.get("access_token"), str) and isinstance(tokens.get("refresh_token"), str))
    check("token_type = bearer", tokens.get("token_type") == "bearer",
          f"实际 {tokens.get('token_type')!r}")

# 错误密码
r = client.post("/auth/login", data={"username": username, "password": "wrongpass"})
check("错误密码 → 401", r.status_code == 401, f"实际 {r.status_code}")
check("401 带 WWW-Authenticate: Bearer",
      r.headers.get("www-authenticate") == "Bearer",
      f"实际 {r.headers.get('www-authenticate')!r}")

# /users/me
if tokens:
    r = client.get("/users/me", headers=bearer(tokens["access_token"]))
    check("GET /users/me → 200 且是本人",
          r.status_code == 200 and r.json().get("username") == username,
          f"实际 {r.status_code} {r.text}")

    # 刷新
    r = client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    check("POST /auth/refresh → 200", r.status_code == 200, f"实际 {r.status_code}")
    if r.status_code == 200:
        check("刷新返回新的 access_token", isinstance(r.json().get("access_token"), str))

    # 用 access 冒充 refresh
    r = client.post("/auth/refresh", json={"refresh_token": tokens["access_token"]})
    check("access 冒充 refresh → 401", r.status_code == 401, f"实际 {r.status_code}")

# ---------- 4. 清理 ----------
if user_id is not None:
    db = Session(engine)
    try:
        db.execute(delete(models.User).where(models.User.id == user_id))
        db.commit()
    finally:
        db.close()

print()
if errors:
    print(f"有 {len(errors)} 个测试没通过：")
    for e in errors:
        print("  " + e)
else:
    print("🎉 全部通过！Task 1 = ✅")
