# 第五阶段阶段项目 · 实时协作 Todo — 学习笔记

> 目标：把第五阶段的 Docker / Celery / 索引 / WebSockets 串成一个真实应用。
> 结果：Task 1–5 全部完成，check_task1–5 共 **120 项断言全绿**。
> 目录：`5架构设计/阶段项目-实时协作Todo/`

## 项目形态

```
        ┌──────────────┐          ┌──────────────┐
        │  PostgreSQL  │          │    Redis     │
        │ 业务数据      │          │ Pub/Sub +    │
        │              │          │ Celery broker│
        └──────┬───────┘          └──────┬───────┘
               │                         │
       ┌───────┴────────┐                │
       │      api       │◄───────────────┘
       │ uvicorn REST+WS │
       └───────┬────────┘
               │ 同一 Redis
       ┌───────┴────────┐
       │ worker   beat  │
       │ Celery 到期提醒 │
       └────────────────┘
```

事件链路（Task 3 搭桥，Task 4 复用）：

```
HTTP 路由 ──publish_event──► Redis 频道 collab:events
                                   │
                     每个 API 进程的 start_listener
                                   │
                          manager.broadcast_to_room
                                   │
                    本进程内 rooms[list_id] 的 WS 连接
```

---

## 一、知识点讲解

### Task 1 · 数据模型（四张表）

```
users ──< todo_lists          owner_id：清单是谁建的
users ──< list_members >── todo_lists   多对多：谁在哪张清单里
todo_lists ──< todos          list_id：todo 属于哪张清单
users ──< todos               created_by：todo 是谁加的
```

- **清单 vs 条目**：`todo_lists` 是容器（一行），`todos` 是条目（多行）。共享发生在清单层，所以成员表挂清单。
- **设计 A（本项目采用）**：owner 创建清单时**同时写入 `list_members`**。权限判断统一成「成员行是否存在」，`owner_id` 只用于管理员操作（邀请/移除/删清单）。
  - 好处：`GET /lists` 只需按 `user_id` join 成员表，一条路。
  - 代价：创建清单必须插两行（`add → flush → 插成员 → commit`）。
- **联合主键**：`list_members (list_id, user_id)` 两个外键都 `primary_key=True`，同一用户在同一清单里天然只能有一行，不需额外 UNIQUE。
- **`created_by` ≠ `owner_id`**：Bob 在 Alice 的清单里加的 todo，`created_by=Bob`，清单 `owner_id=Alice`。
- **`due_at`**：`Mapped[datetime | None]` + `DateTime(timezone=True)`（PG `timestamptz`），存 UTC。
- **`reminded`**：提醒发过没有，Celery 扫描靠它防重复推送。
- **relationship**：`relationship` 不是数据库列，是导航属性，访问时才发 SQL（N+1 来源）。
  - `User.owned_lists → list[TodoList]`，`User.memberships → list[ListMember]`（形状不同！）
  - `TodoList.members → list[ListMember]`，不是 `list[User]`；要用户名得 `[m.user.username for m in list.members]`
- **cascade**：`cascade="all, delete-orphan"` 只在 ORM 操作时生效；手写 SQL `DELETE` 不会级联。
- **Alembic**：差异驱动；`env.py` 必须 `import models`，否则 metadata 为空、生成空迁移。

### Task 2 · REST + 两级权限 + 索引

- **嵌套路由**：`/lists/{list_id}/todos` —— 权限是清单级，list_id 必须在路径里。
- **两级门禁**：
  - `get_member_list`：成员行存在？否 → **404**（不泄露清单是否存在）
  - `get_owner_list`：先过成员门（404），再比 `owner_id` → 否 → **403**
- **404 vs 403**：404 = 「不存在或你不是成员」；403 = 「你是成员，但没管理员权限」。
- **创建清单**：`db.add(list)` → `db.flush()`（拿到 `list.id`，**flush 返回 None**）→ 插 owner 成员行 → `commit`。
- **`scalar` vs `scalars`**：`db.scalar(stmt)` 返回单个值/None；`db.scalars(stmt)` 返回结果集，再 `.all()`。
- **联合主键 `db.get`**：`db.get(models.ListMember, (list_id, user_id))` —— 传一个 tuple。
- **`exclude_unset`**：PATCH 里区分「没传」与「传了 null」；`due_at: null` 表示清空。
- **IDOR 防御**：`_get_todo(list_id, todo_id)` 必须同时按 id 和 list_id 查；只按 id 查，成员就能拿自己清单的路径操作别人清单的 todo。
- **索引（学习项 24 的应用）**：
  - `list_members(user_id)`：联合主键最左前缀是 `list_id`，只查 user_id 用不上 → 全表扫描。
  - `todos(list_id)`：外键不自动建索引。
  - **部分索引** `ix_todos_due_at_pending ON todos(due_at) WHERE done = false AND due_at IS NOT NULL`：只为 Celery 会扫的那部分行建索引，索引小、写入省。

### Task 3 · WebSocket 实时同步

- **房间 = 清单 id**：`rooms: dict[str, list[WebSocket]]`，同清单在线成员一个房间。
- **端点顺序**：`accept()` → query token 验签 → 查 `list_members` → `connect` → 循环。
  - 先 accept 才能把 `close(1008)` 关闭码传给客户端。
  - 浏览器 WS API 不能带 `Authorization` 头 → token 走 query 参数。
- **1008** = policy violation（没权限/无效 token）。
- **广播**：遍历 `list(self.rooms.get(...))` 的**拷贝**；单条 send 失败 → `except Exception` → `disconnect` 掉它，别让一条死连接崩掉整个监听任务（裸 `except:` 还会吞掉 `asyncio.CancelledError`，导致关闭卡住）。
- **跨进程桥**：HTTP 不直接调 manager（多 worker 时连接不在本进程），统一 `publish_event` → Redis → 每个 API 进程一个 `start_listener` → 本地广播。
- **lifespan**：启动 `start_listener`（先 `await subscribe` 再返回，避免启动竞态），关闭 `task.cancel()`。
- **事件契约**：`todo.created` / `todo.updated`（带 `todo` dict）/ `todo.deleted`（只带 `todo_id`）；都在 **commit 之后**发布；ORM 用 `TodoRead.model_validate(todo).model_dump(mode="json")`。

### Task 4 · Celery 到期提醒

- **Beat vs Worker**：beat 只按时间投递任务（第三个进程），worker 才执行。
- **查询四条件**：`done=false`、`reminded=false`、`due_at` 非空、`due_at <= now(UTC)`。
- **顺序**：先标记 `reminded=True` + `commit`，**再**逐条 `publish_event("reminder")`。
  - 先发后提交 → 下一轮还会重复提醒。
  - 先全部攒 `payloads`，commit 后统一发。
- **worker 没有 WS 连接**：提醒必须走 Redis Pub/Sub，由 API 进程的监听任务转发。
- **Session**：`try/finally: db.close()`，每次任务归还连接。
- **测试**：`task.apply()` 同步执行（eager），不需要 worker；真实链路由 `check_task4.py` 验证（仍然经过 Redis）。

### Task 5 · Docker Compose 编排

- **六服务**：`postgres` / `redis` / `migrate`（一次性）/ `api` / `worker` / `beat`。
- **容器内用服务名当主机名**：`postgres`、`redis`，不是 `localhost`。
- **healthcheck + `condition: service_healthy`**：启动 ≠ 就绪。
- **`migrate` + `service_completed_successfully`**：`alembic upgrade head` 成功退出后，api/worker/beat 才启动。
- **端口**：宿主机 5432/6379 被本机占用 → 容器映射 5433/6380；api 8000。
- **Dockerfile 层缓存**：先 `COPY requirements.txt` + `pip install`，再 `COPY . .`；反过来改代码就重装依赖。
- **单镜像多服务**：四个服务共用 `todo-api` 镜像，只是 `command` 不同（compose 默认镜像名 `<project>-<service>`）。
- **环境变量**：`DATABASE_URL` / `REDIS_URL` / `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` / `SECRET_KEY`，compose 里用 YAML 锚点 `&app-env` / `*app-env` 复用。

---

## 二、练习 ↔ 知识点映射

| Task | TODO | 知识点 |
|------|------|--------|
| 1 | models TODO 1–2 | 四表模型、联合主键、多对多关系、`ForeignKey("表名.列名")` |
| 2 | deps TODO 1–2 | 成员门禁 / owner 门禁、404 vs 403、join 查询 |
| 2 | lists TODO 3–9 | 创建清单 flush、`GET /lists` join、成员增删查、联合主键 `db.get` |
| 2 | todos TODO 10–14 | `_get_todo` 防 IDOR、`exclude_unset`、`?done=` 过滤 |
| 2 | models TODO 15–17 | 最左前缀索引、外键索引、部分索引 |
| 3 | ws TODO 1–4 | ConnectionManager 房间、accept/1008、broadcast 拷贝、死连接隔离 |
| 3 | todos TODO 5–7 | commit 后发布事件、ORM → JSON |
| 4 | tasks TODO 1–3 | Beat/Worker、四条件扫描、先提交后发布防重复 |
| 5 | Dockerfile TODO | 六指令、层缓存、容器化启动 |

---

## 三、问题与纠错全记录

### 用户主动提问（提问 = 需要再讲）

1. **四表关系图看不懂** → 用 Alice 建「买菜」、邀请 Bob 的**具体数据行**逐表展示；`todo_lists` 1 行、`todos` N 行、`list_members` 每成员 1 行。
2. **owner 要不要写进 list_members** → 选了设计 A：统一权限判断；代价是创建清单插两行。
3. **`todo_lists` 和 `todos` 的区别** → 容器 vs 条目；Trello 看板 vs 卡片。
4. **`get_member_list` 是干啥的** → 后端版路由守卫：每个清单相关接口的前置门禁；不关心 owner 还是协作者，只问「是不是成员」。
5. **join 语句看不懂** → 拆成 `select`（FROM）/`join`（ON）/`where`（筛选）/`db.scalar`（执行）四步，并画出 join 后的临时大表（清单 10 因两个成员出现两行）。
6. **「清单 id 和 owner_id 一匹配就行」** → 混淆 owner 与成员。Bob `id=2`、清单 `owner_id=1`，只比 owner_id 会把协作者拒之门外；成员信息只在 `list_members`。
7. **「直接查所有有我的清单」** → 那是 `GET /lists`；`get_member_list` 查的是 URL 里**这一张**，少了 `id == list_id` 会返回错误的清单。
8. **broadcast 第 3 步「发送失败移除连接」不理解** → 一条死连接抛异常会冒到 `_listen`，把整个进程的监听任务搞崩；必须单条 try 隔离。
9. **双 accept 不理解** → `accept()` 是握手接通，只能一次；端点和 manager 都调 → `RuntimeError: ... got 'websocket.accept'`（用最小实验复现）。约定：端点负责握手，manager 只登记房间。

### 踩坑（现象 → 原因 → 解决）

**Task 1**
- `ForeignKey("user.id")` → `NoForeignKeysError` / 外键指向检查失败 → 数据库世界用**表名** `users`，不是类名 `User`。

**Task 2**
- `get_member_list` 只写 `if None: raise`，忘 `return` → 调用方拿到 None → 补 `return todo_list`。
- `get_owner_list` 用 `try/except:` 包住 → 自己抛的 403 被裸 except 吞成 404 → 去掉 try/except，让 404 自然冒泡。
- `list_id = db.flush()` → `list_members.list_id` 为 NULL → `IntegrityError` → `db.flush()` 返回 None，id 在 `todo_list.id`。
- `db.scalar(stmt).all()` → AttributeError → 多行用 `db.scalars(stmt).all()`。
- 列表推导转换 MemberRead 卡住 → 用 JS `members.map(...)` 类比。
- `db.refresg` / `stmt.shere` 拼写 → AttributeError。
- 事件类型 `todo.update` → 契约是 `todo.updated`。
- 索引名 `ix_list_member_user_id` / `ix_todo_list_id` 少 s → 名字是契约。
- `__table_args__ = (Index(...))` 单元素漏逗号 → `ArgumentError: must be a tuple`。
- Todo 类写了两个 `__table_args__` → 后者覆盖前者，第一个索引消失 → 合成一个元组。

**Task 3**
- 端点与 `manager.connect` 双 accept → `RuntimeError: Expected ASGI message ... but got 'websocket.accept'`。
- `ws.remove()` → 不存在 → 复用 `self.disconnect(list_id, ws)`。
- 裸 `except:` → 吞 `asyncio.CancelledError` → 用 `except Exception`。
- `conns.len()` → JS 思维 → `if not conns`。
- `return await websocket.close(...);` 行尾分号 → Python 不需要。
- 事件类型 `todo.update` → `todo.updated`。

**Task 4**
- 循环变量 `todo` 残留 → 多条到期只发最后一条 → 每条攒进 `payloads`。
- 空结果时直接引用 `todo` → `UnboundLocalError` → 用空列表承载。
- 缺 `return len(payloads)` → count=None。
- 缺 `try/finally: db.close()` → 连接泄漏。
- 对已经转好的 dict 再 `model_validate` 一次 → 多余，直接发 `data`。

**Task 5**
- Dockerfile `COPY requirements.txt` 缺目标 → `COPY requirements.txt .`。
- `docker compose up --build` 在中文路径报 `failed to dial gRPC ... x-docker-expose-session-sharedkey ... non-printable ASCII characters` → Compose v5 的 **bake** 在非 ASCII 路径下的 bug；普通 `docker build` 正常 → 手动 `docker build -t todo-api .` + `docker tag` 四个镜像 + `docker compose up -d --no-build`。

---

## 四、踩坑速查表

| 错误写法 | 报错/现象 | 正确写法 |
|----------|-----------|----------|
| `ForeignKey("user.id")` | NoForeignKeysError | `ForeignKey("users.id")` |
| 查到后忘 `return` | 调用方拿到 None | `return todo_list` |
| `try/except:` 包 403 | 403 变 404 | 不包，让 HTTPException 冒泡 |
| `list_id = db.flush()` | 成员行 list_id 为 NULL | `db.flush(); list_id = todo_list.id` |
| `db.scalar(stmt).all()` | AttributeError | `db.scalars(stmt).all()` |
| `db.get(ListMember, a, b)` | 参数错误 | `db.get(ListMember, (a, b))` |
| `if done:` | False 被当成没传 | `if done is not None:` |
| `__table_args__ = (Index(...))` | ArgumentError | `(Index(...),)` |
| 同一类两个 `__table_args__` | 后者覆盖前者 | 合并成一个元组 |
| 端点 + connect 双 accept | RuntimeError websocket.accept | 端点 accept，connect 只登记 |
| `ws.remove()` | AttributeError | `self.disconnect(list_id, ws)` |
| `except:` | 吞 CancelledError | `except Exception:` |
| `conns.len()` | AttributeError | `if not conns` |
| 先 publish 后 commit | 下一轮重复提醒 | 先 commit 再 publish |
| worker 里直接调 manager | 跨进程拿不到连接 | `publish_event` → Redis |
| `COPY requirements.txt` | COPY 需要两个参数 | `COPY requirements.txt .` |
| compose bake + 中文路径 | non-printable ASCII header | `docker build` 手动构建 + `up --no-build` |
