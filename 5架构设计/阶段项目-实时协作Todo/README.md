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
| 2 | REST：清单、成员、todo CRUD + 权限 + 索引 | 🔄 进行中 |
| 3 | WebSocket 实时同步（房间 = 清单）+ Redis Pub/Sub 桥 | ⬜ |
| 4 | Celery 到期提醒（beat → worker → WS） | ⬜ |
| 5 | Docker Compose 多服务编排 + 端到端验证 | ⬜ |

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
