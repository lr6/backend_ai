"""
第五阶段 · 阶段项目 · Task 5 — 端到端检查

前提：
  1. Dockerfile 的 6 条指令已写好
  2. Docker Desktop 在运行
  3. 已经在本目录执行过: docker compose up -d --build

运行: ../../.venv/bin/python check_task5.py
全部通过 = Task 5 完成 ✅（第五阶段收尾）

检查内容：
  六个服务状态 → API 可用 → 注册/建清单/建到期 todo
  → 手动让 worker 执行 scan_due_todos（走真实 broker）
  → 宿主机订阅容器 Redis 收到 reminder
  → 容器 Postgres 里 reminded=true
"""

import json
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import httpx
import redis

BASE = "http://127.0.0.1:8000"
CHANNEL = "collab:events"
PROJECT_DIR = str(Path(__file__).resolve().parent)

errors = []


def check(name, cond, detail=""):
    if cond:
        print(f"✅ {name}")
    else:
        errors.append(f"{name} {detail}")


def compose(*args, timeout=120):
    """在项目目录里执行 docker compose 命令。"""
    return subprocess.run(
        ["docker", "compose", *args],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


# ============================================================
# 1. 服务状态
# ============================================================
services = {}
try:
    proc = compose("ps", "-a", "--format", "json")
    out = proc.stdout.strip()
    if out.startswith("["):
        items = json.loads(out)
    else:
        items = [json.loads(line) for line in out.splitlines() if line.strip()]
    services = {item.get("Service"): item for item in items}
except Exception as e:
    errors.append(f"docker compose ps 失败: {type(e).__name__}: {e}")

if not services:
    print("没有读到任何服务。Docker 在运行吗？执行过 docker compose up -d --build 吗？")

for name in ("postgres", "redis", "api", "worker", "beat"):
    item = services.get(name)
    check(f"服务 {name} 在运行",
          item is not None and item.get("State") == "running",
          f"实际 {item.get('State') if item else '不存在'}")

migrate = services.get("migrate")
check("migrate 已成功退出（exit 0）",
      migrate is not None and migrate.get("State") == "exited" and migrate.get("ExitCode") == 0,
      f"实际 {migrate.get('State') if migrate else '不存在'} / exit {migrate.get('ExitCode') if migrate else '?'}")


# ============================================================
# 2. API 就绪
# ============================================================
api_ready = False
for _ in range(30):
    try:
        if httpx.get(f"{BASE}/openapi.json", timeout=2).status_code == 200:
            api_ready = True
            break
    except Exception:
        pass
    time.sleep(1)
check("API 在 8000 端口可访问", api_ready)


# ============================================================
# 3. 业务数据 + 真实 worker 链路
# ============================================================
list_id = None
todo_id = None
token = None
suffix = uuid4().hex[:6]

if api_ready:
    client = httpx.Client(base_url=BASE, timeout=10)
    username = f"compose_{suffix}"
    password = "12345678"

    r = client.post("/auth/register", json={"username": username, "password": password})
    check("注册 → 201", r.status_code == 201, f"实际 {r.status_code} {r.text}")

    r = client.post("/auth/login", data={"username": username, "password": password})
    token = r.json().get("access_token") if r.status_code == 200 else None
    check("登录拿到 token", token is not None, f"实际 {r.status_code} {r.text}")

    headers = {"Authorization": f"Bearer {token}"}

    if token:
        r = client.post("/lists", json={"title": "compose 测试"}, headers=headers)
        check("创建清单 → 201", r.status_code == 201, f"实际 {r.status_code} {r.text}")
        if r.status_code == 201:
            list_id = r.json()["id"]

        # 先订阅容器 Redis，再创建到期 todo：即使 beat 恰好先扫到，也不会漏消息
        pubsub = redis.Redis(host="127.0.0.1", port=6380, decode_responses=True).pubsub()
        pubsub.subscribe(CHANNEL)

        due = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
        r = client.post(f"/lists/{list_id}/todos",
                        json={"title": "到期提醒", "due_at": due}, headers=headers)
        check("创建到期 todo → 201", r.status_code == 201, f"实际 {r.status_code} {r.text}")
        if r.status_code == 201:
            todo_id = r.json()["id"]

        # 让真实 worker 执行一次（celery call 走 broker，worker 消费）
        proc = compose("exec", "-T", "worker", "celery", "-A", "celery_app",
                       "call", "tasks.scan_due_todos")
        check("向 worker 投递 scan_due_todos", proc.returncode == 0,
              f"实际 returncode={proc.returncode} {proc.stderr[-300:]}")

        # 等 reminder 事件（忽略 todo.created 等其它事件）
        reminder = None
        deadline = time.time() + 40
        while time.time() < deadline:
            msg = pubsub.get_message(timeout=1)
            if msg and msg.get("type") == "message":
                try:
                    data = json.loads(msg["data"])
                except json.JSONDecodeError:
                    continue
                if data.get("type") == "reminder":
                    reminder = data
                    break

        check("宿主机订阅到 reminder 事件", reminder is not None,
              "40 秒内没收到 —— worker 没执行？Redis 频道名不对？")
        if reminder:
            check("提醒的是这条 todo",
                  (reminder.get("todo") or {}).get("id") == todo_id,
                  f"实际 {(reminder.get('todo') or {}).get('id')}")
            check("提醒事件带 list_id", reminder.get("list_id") == list_id)

        pubsub.close()

        # 容器内数据库状态
        if todo_id:
            proc = compose("exec", "-T", "postgres", "psql", "-U", "collab", "-d", "collab",
                           "-tAc", f"SELECT reminded FROM todos WHERE id = {todo_id}")
            check("容器数据库里 reminded=true", proc.stdout.strip() == "t",
                  f"实际 {proc.stdout.strip()!r} {proc.stderr[-200:]}")

        # 清理业务数据（容器库是一次性的，这里只是保持干净）
        if list_id:
            r = client.delete(f"/lists/{list_id}", headers=headers)
            check("删除清单 → 204", r.status_code == 204, f"实际 {r.status_code}")

    client.close()


print()
if errors:
    print(f"有 {len(errors)} 个测试没通过：")
    for e in errors:
        print("  " + e)
else:
    print("🎉 全部通过！Task 5 = ✅")
