# 🛠️ 第五阶段阶段项目：实时协作 Todo

> 把第五阶段学到的 **Docker / Celery / 数据库索引 / WebSockets** 串成一个真实应用。

## 最终形态

```
              ┌──────────────┐        ┌──────────────┐
              │  PostgreSQL  │        │    Redis     │
              │  业务数据     │        │ 缓存 / broker │
              │              │        │  Pub/Sub     │
              └──────┬───────┘        └──────┬───────┘
                     │                       │
         ┌───────────┴───────────┐           │
         │         api           │◄──────────┘
         │  uvicorn: REST + WS   │
         └───────────┬───────────┘
                     │ 同一个 Redis
         ┌───────────┴───────────┐
         │  worker     beat      │
         │  Celery 到期提醒       │
         └───────────────────────┘
```

一条 `docker compose up --build` 起全套。

## 功能

- **清单（list）共享**：用户创建清单，按用户名邀请成员；成员共同编辑清单里的 todo。
- **实时同步**：任何成员增删改 todo → 同清单所有在线成员立刻收到 WebSocket 事件。
- **到期提醒**：todo 有 `due_at`，Celery Beat 每分钟扫描 → Worker 发提醒 → 经 Redis Pub/Sub → WebSocket 推给在线成员。
- **全部 Docker 化**：postgres / redis / api / worker / beat 五个服务。

## 目录

```
阶段项目-实时协作Todo/
├── config.py            # 环境变量（数据库 / Redis / 密钥）
├── database.py          # engine / SessionLocal / Base / get_db
├── models.py            # ★ Task 1：四张表
├── schemas.py           # Pydantic 请求 / 响应模型
├── security.py          # bcrypt + JWT
├── deps.py              # get_current_user 等依赖
├── routers/
│   ├── auth.py          # 注册 / 登录 / 刷新
│   ├── lists.py         # ★ Task 2：清单 + 成员
│   └── todos.py         # ★ Task 2：todo CRUD
├── ws.py                # ★ Task 3：ConnectionManager + 房间
├── events.py            # ★ Task 3：Redis Pub/Sub 桥
├── celery_app.py        # ★ Task 4：Celery 实例
├── tasks.py             # ★ Task 4：到期扫描 + 提醒
├── main.py              # 组装 app
├── alembic/             # 迁移
├── check_task1.py       # Task 1 端到端检查
└── docker-compose.yml   # ★ Task 5
```

## Task 进度

| Task | 内容 | 状态 |
|------|------|------|
| 1 | 骨架 + 数据模型（users / todo_lists / list_members / todos）+ Alembic | ✅ 2026-12-04 |
| 2 | REST：清单、成员、todo CRUD + 权限 + 索引 | ✅ 2026-12-08（check_task2.py 44 项） |
| 3 | WebSocket 实时同步（房间 = 清单）+ Redis Pub/Sub 桥 | ✅ 2026-12-08（check_task3.py 17 项） |
| 4 | Celery 到期提醒（beat → worker → WS） | ✅ 2026-12-08（check_task4.py 12 项） |
| 5 | Docker Compose 多服务编排 + 端到端验证 | ✅ 2026-12-08（check_task5.py 17 项） |

🎉 五个 Task 全部完成：check_task1–5 共 **120 项断言全绿**。

## Task 1 操作步骤

在**本目录**下执行（`../../.venv` 是项目根目录的虚拟环境）：

```bash
# 1. 写 models.py 里的三个 TODO，反复运行直到全绿
../../.venv/bin/python models.py

# 2. 生成迁移（autogenerate 是差异驱动：模型里有表、库里没有 → 生成 create_table）
../../.venv/bin/alembic revision --autogenerate -m "create users, lists, members, todos"

# 3. 应用迁移
../../.venv/bin/alembic upgrade head

# 4. 用 psql 看一眼四张表 + alembic_version
psql collab_todo_db -c "\dt"

# 5. 端到端检查：表结构 + 注册/登录/刷新/me
../../.venv/bin/python check_task1.py
```

全部 ✅ 即 Task 1 完成。

## Task 2 操作步骤

```bash
# 1. 实现权限公共函数
#    deps.py            TODO 1–2（get_member_list / get_owner_list）
# 2. 实现清单 + 成员路由
#    routers/lists.py   TODO 3–9（创建/列表/详情/删除 + 成员增删查）
# 3. 实现 todo 路由
#    routers/todos.py   TODO 10–14（_get_todo + 增删改查）
# 4. 加索引
#    models.py          TODO 15–17（user_id / list_id / 到期部分索引）

# 5. 模型自测（含索引检查）
../../.venv/bin/python models.py

# 6. 生成第二个迁移（只包含索引）
../../.venv/bin/alembic revision --autogenerate -m "add indexes"
#    检查：应出现 3 个 op.create_index，
#    ix_todos_due_at_pending 带 postgresql_where=...
../../.venv/bin/alembic upgrade head

# 7. 端到端检查：清单/成员/权限/todo/索引
../../.venv/bin/python check_task2.py
```

全部 ✅ 即 Task 2 完成。

## Task 3 操作步骤

已给好、不用改：

- `events.py` — `publish_event` 发事件 + Redis 监听任务转给本进程 WS
- `main.py` — lifespan 里启动/关闭监听任务
- 事件协议（HTTP 和 Celery 统一用）：
  ```json
  {"list_id": 10, "type": "todo.created", "todo": {...}}
  {"list_id": 10, "type": "todo.updated", "todo": {...}}
  {"list_id": 10, "type": "todo.deleted", "todo_id": 5}
  ```

你要实现：

- `ws.py` TODO 1–4：
  - `ConnectionManager.connect / disconnect / broadcast_to_room`（房间 = 清单 id）
  - `/ws/lists/{list_id}?token=...` 端点：accept → query token 鉴权 → 成员校验 → 进房间 → 循环（支持 ping/pong）
- `routers/todos.py` TODO 5–7：创建/更新/删除 commit 之后调用 `events.publish_event`

检查（需要 Redis 在跑）：

```bash
../../.venv/bin/python check_task3.py
```

全部 ✅ 即 Task 3 完成。

## Task 4 操作步骤

已给好、不用改：

- `celery_app.py` — broker（Redis db0）/ backend（Redis db1）+ Beat 每 60 秒投递 `scan_due_todos`
- `config.py` — `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND`
- `check_task4.py`

你要实现 `tasks.py` 的 TODO 1–3：

1. 查询：`done=false AND reminded=false AND due_at 非空 AND due_at <= now`
2. 每条标记 `reminded = True`，先 `commit`
3. commit 之后 `events.publish_event(list_id, {"type": "reminder", "todo": {...}})`

检查（用 `task.apply()` 同步执行，不需要起 worker）：

```bash
../../.venv/bin/python check_task4.py
```

真实运行（两个终端）：

```bash
../../.venv/bin/celery -A celery_app worker --loglevel=info --pool=solo
../../.venv/bin/celery -A celery_app beat --loglevel=info
```

全部 ✅ 即 Task 4 完成。

## Task 5 操作步骤

你要写：`Dockerfile` 的 6 条指令（TODO）。其余已给好：

- `docker-compose.yml` — 六个服务
- `.dockerignore` — 别把 `.venv` / 缓存打进镜像
- `check_task5.py` — 端到端检查

读 compose 时重点看三处：

1. **容器之间用服务名当主机名**：`postgres` / `redis`，不是 `localhost`
2. **healthcheck + `depends_on: condition: service_healthy`**：启动 ≠ 就绪
3. **`migrate` 一次性服务 + `service_completed_successfully`**：迁移成功退出后，api/worker/beat 才启动

启动（先确保 Docker Desktop 在运行）：

```bash
docker compose up -d --build
docker compose ps -a
docker compose logs -f api     # 可选，看启动日志
```

检查：

```bash
../../.venv/bin/python check_task5.py
```

它会验证：六个服务状态 → API 可用 → 注册/建清单/建到期 todo → 通过真实 broker 投递 `scan_due_todos` 给 worker → 宿主机订阅容器 Redis（6380）收到 reminder → 容器 Postgres 里 `reminded=true`。

收尾：

```bash
docker compose down -v     # 连数据卷一起删
```

全部 ✅ 即 Task 5 完成，第五阶段收尾。

> 端口说明：宿主机 5432 / 6379 已被本机的 PostgreSQL / Redis 占用，
> 所以容器映射到 **5433** / **6380**；api 用 8000。
