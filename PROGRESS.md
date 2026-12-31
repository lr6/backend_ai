# 📊 学习进度追踪

> **单一真相来源** — 所有学习进度记录在此。
> 每次学习会话结束后必须更新此文件。
> Claude 打开项目时首先读取此文件。

---

## 🟢 当前状态

| 项目 | 值 |
|------|-----|
| **当前阶段** | 第六阶段：生产就绪 ✅ |
| **当前学习项** | 32 System Design ✅ 短链接、Twitter 关注信息流、一对一即时聊天均已完成 |
| **总进度** | 主路线 **32 / 32** ✅ 第一至第六阶段的学习项及路线内阶段项目均已完成 |
| **预科进度** | 第零阶段 **6 / 6** ✅ |
| **已完成阶段** | 第零阶段 ✅、第一阶段 ✅、第二阶段 ✅、第三阶段 ✅、第四阶段 ✅、第五阶段 ✅、第六阶段 ✅ |
| **最近学习日期** | 2026-12-31 |
| **最近学习内容** | 已完成[第 32 章复盘与笔记](6生产就绪/32SystemDesign/notes.md)。[练习 1–12](6生产就绪/32SystemDesign/practice.py) 共 91/91 项通过。已确认理解[即时聊天架构与投递流程](6生产就绪/32SystemDesign/chat-architecture.md)。 |

> **进度口径**：32 项指 `FRONTEND_TO_FULLSTACK.md` 里编号 1–32 的主路线；第零阶段 0.1–0.6 是 Python 预科，不在编号内，单独计 6/6。已学主题合计 32 + 6 = 38 个。

---

## 📋 学习进度明细

### 第零阶段：Python 语言速通（1-2 周）

| # | 状态 | 学习项 | 完成日期 | 笔记 |
|---|------|--------|---------|------|
| 0.1 | ✅ | **语法基础** — 变量、函数、循环、条件 | 2026-08-11 | f-string、缩进、切片、list/dict 基础操作 |
| 0.2 | ✅ | **数据结构** — list、dict、tuple、set | 2026-08-12 | 列表/字典推导式、切片、tuple解包、set交集、dict.get() 安全访问 |
| 0.3 | ✅ | **类型提示 (Type Hints)** — `def foo(x: int) -> str` | 2026-08-12 | str \| None、list[int]、TypedDict、Callable、类型别名 |
| 0.4 | ✅ | **虚拟环境 & 包管理** — venv、pip、pyproject.toml | 2026-08-12 | venv创建/激活、pip install、requirements.txt、pyproject.toml、sys.prefix检测 |
| 0.5 | ✅ | **异步基础** — async/await、asyncio | 2026-08-13 | async/await、gather 并发、create_task、asyncio.run 入口 vs await、gather(*arr) 解包 |
| 0.6 | ✅ | **Pydantic** — 数据校验与序列化 | 2026-08-13 | BaseModel、ValidationError、coercion、Field 约束、model_dump、嵌套模型 |

> 🛠️ 阶段项目：用纯 Python（不用框架）写一个命令行 Todo 工具

| 阶段项目 | 状态 | 完成日期 |
|----------|------|---------|
| CLI Todo 工具 | ✅ | 2026-08-14 |

---

### 第一阶段：API 设计思维转换（2 周）

| # | 状态 | 学习项 | 完成日期 | 笔记 |
|---|------|--------|---------|------|
| 1 | ✅ | **FastAPI 入门** — 路由、请求体、查询参数、路径参数 | 2026-08-24 | 路由/路径参数/查询参数/请求体 + TestClient；踩坑：字段写成嵌套 class |
| 2 | ✅ | **REST API 设计** — 资源建模、状态码、分页、错误处理 | 2026-08-24 | in 方向/return 位置/状态码 vs body/dict[] vs 对象./return vs raise |
| 3 | ✅ | **FastAPI 进阶** — Depends、中间件、生命周期 | 2026-08-24 | Depends=Hook、中间件=拦截器、lifespan=yield 分界 |
| 4 | ✅ | **自动文档** — Swagger UI、OpenAPI 规范 | 2026-08-24 | Swagger UI=Postman、openapi.json=契约、模型被引用才进文档 |

> 🛠️ 阶段项目：用 FastAPI 写一个 Todo API（CRUD + 数据存内存）

| 阶段项目 | 状态 | 完成日期 |
|----------|------|---------|
| FastAPI Todo API | ✅ | 2026-08-24 |

---

### 第二阶段：数据持久化（2-3 周）

| # | 状态 | 学习项 | 完成日期 | 笔记 |
|---|------|--------|---------|------|
| 5 | ✅ | **PostgreSQL** — SQL 基础、表设计、JOIN、索引 | 2026-08-25 | SQL CRUD ✅、表设计 ✅、JOIN ✅、索引 ✅ |
| 6 | ✅ | **SQLAlchemy 2.0** — ORM 模型定义、Session、查询 | 2026-08-27 | Mapped/mapped_column=2.0、select构造≠执行、session.get特例、relationship两端镜像、属性名是契约、default兜非空 |
| 7 | ✅ | **Alembic** — 数据库迁移 | 2026-08-30 | 迁移=数据库的Git、autogenerate差异驱动、down_revision迁移链、downgrade回滚、alembic_version版本跟踪 |
| 8 | ✅ | **Transactions** — ACID、事务隔离级别 | 2026-08-30 | 原子性=commit/rollback 打包、隔离级别快照、FOR UPDATE 锁到事务结束 |
| 9 | ✅ | **Normalization** — 范式化与反范式化 | 2026-10-13 | 1NF原子/2NF部分依赖(真子集,前提复合主键)/3NF传递依赖(A→B→C)；拆表=提取公共部分；**薄弱：嵌套结构「这一层是什么类型」两次栽跟头** |
| 10 | ✅ | **N+1 Problem** — selectinload / joinedload | 2026-10-14 | 懒加载 lazy="select"、N+1=1+N、selectinload 2条/joinedload 1条、`.unique()` 按主键去重、多对一用 joinedload、聚合 func.count 代第三条路 |

> 🛠️ 阶段项目：Todo API 接入 PostgreSQL，SQLAlchemy + Alembic，加上用户表

| 阶段项目 | 状态 | 完成日期 |
|----------|------|---------|
| PostgreSQL Todo API | ✅ | 2026-11-02（Task 1 database.py、Task 2 models.py、Task 3 Alembic 建表、Task 4 schemas + CRUD + uvicorn/curl 验证）|

---

### 第三阶段：认证与安全（1-2 周）

| # | 状态 | 学习项 | 完成日期 | 笔记 |
|---|------|--------|---------|------|
| 11 | ✅ | **JWT** — Access Token / Refresh Token、python-jose | 2026-11-04 | Session 有状态 vs JWT 无状态、Header.Payload.Signature、payload 明文非加密、exp 时间点、双 token、httpOnly cookie、store 吊销 |
| 12 | ✅ | **FastAPI OAuth2** — 依赖注入整合 | 2026-11-09 | Bearer header、form vs JSON、Depends 链、get_current_user、401+WWW-Authenticate、双向 type 校验、router 级依赖 |
| 13 | ✅ | **passlib + bcrypt** — 密码哈希、加盐 | 2026-11-05 | 哈希≠加密（单向/指纹）、彩虹表、随机盐（不保密、防预计算）、cost=2^n 故意慢、`$2b$12$22位盐+31位摘要`、hash/verify/needs_update、bcrypt 与 passlib 版本锁定 |
| 14 | ✅ | **CORS** — 跨域原理、CORSMiddleware | 2026-11-11 | 同源策略=浏览器拦、Origin=协议+域名+端口、简单请求=表单能发的(预检=OPTIONS)、allow_methods/headers 必须显式写、credentials 不能 *、allow_origin_regex 正则放行动态端口、tuple vs set vs list |
| 15 | ✅ | **HTTPS / SSL/TLS** — 证书、加密原理 | 2026-11-11 | TLS 三项保护、证书/CA/域名/有效期验证、握手与密钥分工、TLS 终止 |

> 🛠️ 阶段项目：Todo API 加上注册/登录/JWT 鉴权

| 阶段项目 | 状态 | 完成日期 |
|----------|------|---------|
| 认证 Todo API | ✅ | 2026-11-11（Task 1 数据层 + Alembic、Task 2 security.py、Task 3 schemas、Task 4 认证+受保护路由、Task 5 uvicorn/curl 端到端）|

---

### 第四阶段：工程化（2-3 周）

| # | 状态 | 学习项 | 完成日期 | 笔记 |
|---|------|--------|---------|------|
| 16 | ✅ | **Redis 缓存** — redis-py、缓存策略 | 2026-11-13 | 连接/TTL、Cache-Aside 读、写时删缓存、穿透哨兵、Hash、ZSet 排行榜 |
| 17 | ✅ | **pytest** — fixture、parametrize、mock | 2026-11-14 | 发现规则（test_*.py + test_ 函数）、assert 改写、pytest.raises/match、fixture yield/scope/依赖、conftest.py、parametrize、monkeypatch/MagicMock、mock 边界、ERROR vs FAILED、属性 vs 方法 |
| 18 | ✅ | **httpx + pytest** — API 集成测试、TestClient | 2026-11-14 | TestClient=进程内 ASGI 调用（无网络/端口/uvicorn）、json= vs data=、dependency_overrides（key 是函数对象、值必须可调用、teardown clear）、独立测试库 + 每测试隔离、204 无 body、422 vs 401、getattr=getattr(obj,name)(url) |
| 19 | ✅ | **Nginx** — 反向代理、负载均衡、静态文件 | 2026-11-15 | uvicorn=服务器/FastAPI=app 同进程、正反向代理判断标准、五层配置结构、`proxy_pass` 尾斜杠剥前缀、`proxy_set_header` 三件套、upstream 轮询、location 优先级（`=` > `^~` > 正则 > 最长前缀）、`try_files` SPA 回退；踩坑：`serve` 拼写、块指令后多 `;`、`return` 裸字符串/缺分号、`/img` 缺 `^~` 被正则抢占 |
| 20 | ✅ | **CI/CD** — GitHub Actions | 2026-11-15 | CI=push 自动 lint/test/build、CD 的 Delivery（人工上线）vs Deployment（全自动）；workflow→job→steps，runner 是用完即焚的临时 VM；`uses` vs `run`、`with` 参数、`run: \|` 多行；steps 隐式 `if: success()` 短路、`needs` 等成功、`if` 条件、`secrets` 空值不报错；YAML 坑：`on: a, b` 是字符串、`with:` 要和 `uses` 对齐、不能同行嵌套 key |

> 🛠️ 阶段项目：Todo API + Redis 缓存 + Nginx + 测试 + CI/CD

| 阶段项目 | 状态 | 完成日期 |
|----------|------|---------|
| 工程化 Todo API | ✅ | 2026-11-23（Task 1 config/拆包、Task 2 Redis 缓存、Task 3 pytest 32 测试、Task 4 Nginx 12 断言、Task 5 CI 全绿）|

---

### 第五阶段：架构与系统设计（3-4 周）

| # | 状态 | 学习项 | 完成日期 | 笔记 |
|---|------|--------|---------|------|
| 21 | ✅ | **Docker** — Dockerfile、docker-compose | 2026-11-24 | 镜像/容器/VM、只读层+可写层（build vs run 分界线）、-p 映射、Dockerfile 六行 + 层缓存实测（0.0s vs 17.7s）、.dockerignore 与 .env 泄露、compose 服务名 DNS、healthcheck + service_healthy、命名卷持久化 |
| 22 | ✅ | **Celery + Redis** — 异步任务队列 | 2026-11-27 | broker/worker/backend、进程隔离与序列化、delay/AsyncResult、状态与异常、retry 机制、beat 定时、eager vs 真实 worker |
| 23 | ✅ | **Monolith vs Microservices** — 架构取舍 | 2026-11-27 | 单体 vs 微服务三判据、分布式单体、数据边界不能 JOIN、纵向按业务切 vs 横向按层切、拆分信号、Modular Monolith→Strangler Fig、进程隔离≠微服务 |
| 24 | ✅ | **Database Indexes** — B-Tree、EXPLAIN ANALYZE | 2026-11-28 | B-Tree 矮胖/回表、EXPLAIN 关键指标（rows 估算 vs actual、loops、Filter、Buffers）、选择性、最左前缀、函数失效、ORDER BY+LIMIT、部分索引、外键不自动建索引 |
| 25 | ✅ | **MongoDB** — 文档型数据库、motor 驱动 | 2026-11-30 | 文档≠表（嵌套/数组/无 schema）、embed vs reference（一起读/少量/快照→embed）、motor 异步、查询/更新操作符、聚合管道 $match+$group、应用层 JOIN |
| 26 | ✅ | **WebSockets** — FastAPI WebSocket | 2026-12-01 | HTTP Upgrade 101 握手后升级全双工长连接；`@app.websocket` + accept 必须先、函数体=连接一生、WebSocketDisconnect 正常退出、return→onclose(1000)；ConnectionManager active 存连接对象 + 遍历 list() 拷贝；房间 rooms[room] 列表 + setdefault 取或建（get 只读不写）；JSON 事件协议 receive_json/send_json + type 路由；鉴权 query token + accept 后 close(1008)；HTTP→WS 共享 manager 推送；多进程/多实例需 Redis Pub/Sub、Nginx Upgrade 头、心跳探活 |

> 🛠️ 阶段项目：Todo 实时协作版（WebSocket），后台任务 Celery，Docker 化

| 阶段项目 | 状态 | 完成日期 |
|----------|------|---------|
| 实时协作 Todo | ✅ | 2026-12-08（Task 1 四表模型+Alembic；Task 2 REST+权限+索引 44 项；Task 3 WS 房间广播+Pub/Sub 17 项；Task 4 Celery 到期提醒 12 项；Task 5 Docker Compose 六服务 17 项，合计 120 项全绿）|

---

### 第六阶段：生产就绪（持续）

| # | 状态 | 学习项 | 完成日期 | 笔记 |
|---|------|--------|---------|------|
| 27 | ✅ | **structlog** — 结构化日志 | 2026-12-09 | 日志≠print（级别/时间戳/结构化字段）；bind 返回新 logger（不可变链）；`**` 打包/拆包；configure 的 processors 链 + wrapper_class 级别过滤（低于级别方法直接 return None）；processor 签名 `(logger, method_name, event_dict)`；redact 脱敏；bound_contextvars 请求级上下文 + merge_contextvars；log.exception 必须在 except 内 + format_exc_info；ConsoleRenderer vs JSONRenderer；FastAPI 中间件 request_id 集成 |
| 28 | ✅ | **Prometheus + Grafana** — Metrics、监控面板 | 2026-12-11 | 日志 vs 指标（明细 vs 汇总）、四大黄金信号、Counter/Gauge/Histogram/Summary（判据：会不会下降）、exposition 文本格式、`rsplit` 解析、rate 与重启归零、累计桶与 P95、pull 抓取 + `up`、PromQL（sum by / 5xx 率 / histogram_quantile）、Grafana data source/panel/dashboard；真实 Prometheus 3.16 + Grafana 11.5.2 无 Docker 运行，check.py 10 项全绿 |
| 29 | ✅ | **Circuit Breaker** — 熔断、降级、重试 | 2026-12-17 | [笔记](6生产就绪/29CircuitBreaker/notes.md) · [练习](6生产就绪/29CircuitBreaker/practice.py) · 三态切换、单次试探、重试与幂等、指数退避、Full Jitter、昵称降级 |
| 30 | ✅ | **Rate Limiting** — 限流算法、slowapi | 2026-12-19 | [笔记](6生产就绪/30RateLimiting/notes.md) · [练习](6生产就绪/30RateLimiting/practice.py) · 固定窗口与滑动窗口、Redis Lua、TTL、按用户与方法限流、多 Worker 共享额度 |
| 31 | ✅ | **Kubernetes** — Pod、Service、Deployment | 2026-12-20 | [笔记](6生产就绪/31Kubernetes/notes.md) · [练习](6生产就绪/31Kubernetes/practice.py) · Kind 部署、Pod 自愈、扩缩容、探针与滚动更新 |
| 32 | ✅ | **System Design** — 设计经典系统 | 2026-12-31 | [笔记](6生产就绪/32SystemDesign/notes.md) · [练习](6生产就绪/32SystemDesign/practice.py) · [短链接系统](6生产就绪/32SystemDesign/architecture.md) · [Twitter 关注信息流](6生产就绪/32SystemDesign/feed-architecture.md) · [即时聊天复盘](6生产就绪/32SystemDesign/chat-architecture.md) |

> 第六阶段无独立项目，在实际项目中逐步引入这些能力。

---

## 📝 学习日志

<!--
每次会话结束后，在表格末尾追加一行，记录关键收获和遇到的问题。
表格内不要留空行。内容中的竖线写成 \|，行内代码也一样。
-->

| 日期 | 学习项 | 关键收获 / 问题 |
|------|--------|----------------|
| 2026-08-11 | 0.1 语法基础 | **6个练习全部通过**；<br>**踩坑**：`f-string` 忘加 f、`for in` 遍历了 `range` 而不是参数 |
| 2026-08-12 | 0.2 数据结构 | **7个练习全部通过**；<br>**踩坑**：`range(n)` 从 0 开始忘写起始值、`range(1, n)` 不包含 n |
| 2026-08-12 | 0.3 类型提示 | **7个练习全部通过**；<br>**踩坑**：浮点数精度问题，用 `round()` 保留两位小数；`TypedDict` vs 普通 `dict` 的区别 |
| 2026-08-12 | 0.4 虚拟环境 & 包管理 | **5个练习全部通过**；<br>**踩坑**：Git Bash 下 `source activate` 不生效，改用 `.venv/Scripts/python.exe` 直接调用；and/or 逻辑写反；`'None'`（字符串）vs `None` |
| 2026-08-13 | 0.5 异步基础 | **6个练习全部通过**；<br>**踩坑**：`asyncio.run` 在协程内报 `RuntimeError` 应改用 `await`；`gather(arr)` 要 `*` 展开；`asyncio.sleep` 单位是秒 |
| 2026-08-13 | 0.6 Pydantic | **7个练习全部通过**；<br>**踩坑**：`ValidationError` 要 `try/except` 捕获否则程序崩溃；`validate_age` 与 `negative_price_raises` 的 True/False 语义相反 |
| 2026-08-14 | 阶段项目 CLI Todo | **4 命令全通**；<br>**踩坑**：`json.dump` 参数顺序反、w 模式读空文件报错、`f-string` 硬编码"标题"、`delete` 漏 `save` 只改内存没持久化 |
| 2026-08-24 | 1 FastAPI 入门 | **4 练习全通**；<br>**踩坑**：Pydantic 字段写成了嵌套 `class` 导致 `AttributeError`，字段应直接写在类体里 |
| 2026-08-24 | 2 REST API 设计 | **4 练习全通**；<br>**踩坑**：in 方向搞反、`return` 写循环里、状态码塞 body（犯 2 次）、`dict` 用点访问、`return` 当 `raise` 用 |
| 2026-08-24 | 3 FastAPI 进阶 | **3 练习一次全通无踩坑**；<br>`Depends`=依赖注入、中间件=拦截器、`lifespan`=`yield` 分界线 |
| 2026-08-24 | 4 自动文档 | **4 练习全通**；<br>**踩坑**：参数缺逗号、`title` 拼成 `titlle`、模型没被路由引用不进文档 |
| 2026-08-24 | 阶段项目 FastAPI Todo API | **18 测试全通**；<br>**踩坑**：JS 思维混入（splice/enumerate/三元）、id 塞进请求体模型、路径参数缺 `:int` |
| 2026-08-24 | 5 PostgreSQL（SQL 基础） | **6 练习全通**；<br>**踩坑**：SQL 当 Python 代码写（没引号/没 `conn.execute`）、`execuye`/`NSERT` 拼写、`return cur` 忘 `fetchall` |
| 2026-08-24 | 5 PostgreSQL（表设计） | **6 练习全通**；<br>**踩坑**：`INTERGE` 拼写、INSERT 缺 `RETURNING id`、SELECT 缺 `WHERE`、`fetchone()[0]` vs `fetchone()`、sername/(username) 缺逗号 |
| 2026-08-25 | 5 PostgreSQL（JOIN） | **6 练习全通**；<br>**踩坑**：`==` 当 SQL 相等、`ORDER BY ASC` 语序、`fetchall` 直接 return 忘列表推导、`username` 反复拼错、`GROUP BY` 规则（`u.id` 没进分组键）|
| 2026-08-25 | 5 PostgreSQL（索引） | **6 练习全通**，学习项 5 完成；<br>**踩坑**：`pg_index` 拼错（应 `pg_indexes`）、CREATE 漏 INDEX、`arr.join(',')` 方向写反（JS 数组方法 vs Python 字符串方法）、`fetchall` 忘列表推导（第 3 次）|
| 2026-08-27 | 6 SQLAlchemy 2.0 | **7 练习全通**，学习项 6 完成；<br>**踩坑**：select 构造≠执行（Select no attr / 反复）、count 缺 `select_from`+scalar、`session.get` 误 execute、`commit(user)` 传参、`scalars()` 挂 select、top 缺 `.all()`、done 非空需 default、`relationship` 只写一端忘 import、改名 rela_ 违反契约 |
| 2026-08-28 | 7 Alembic（进行中）| **配置完成**（`alembic.ini` URL + `env.py` `target_metadata` + `models.py`）；<br>**踩坑**：Todo 漏 `__tablename__`（`InvalidRequestError`）、macOS venv 路径是 bin/ 不是 Scripts/、autogenerate 生成空迁移（数据库已有 `create_all` 建的表，差异驱动无差异）；<br>**中断点**见 07Alembic/学习进度快照.md |
| 2026-08-30 | 7 Alembic | 7 练习全通，学习项 7 完成；<br>新建练习库 `alembic_practice_db`（不动 `todo_orm_db`），从零走通完整迁移：autogenerate 生成 `create_table` → upgrade → psql 验证 + `alembic current`；<br>改模型加 `due_date`（`Mapped[date \| None]` → `nullable=True`，`sa.Date()` 由类型注解自动推断）→ 第二个迁移（`down_revision` 成链）；<br>`downgrade -1` 回滚验证列消失再恢复；history/current 看历史。<br>**踩坑核心**：空迁移=无差异，autogenerate 是差异驱动 |
| 2026-08-30 | 8 Transactions | 7 练习全通，学习项 8 完成；新建练习库 `transaction_practice_db`。<br>**核心概念**：ACID、READ COMMITTED vs REPEATABLE READ 快照、`FOR UPDATE` 行锁（锁到事务结束）。<br>**踩坑**：`return` 当 `raise`（第 2 次）、execcute/execcute 拼写（第 N 次）、SQL 字符串缺引号/表名拼错 account、字符串拼接缺空格、**中文输入法弯引号 ‘ ’ 导致 unterminated quoted string**、VALUES 里逗号被引号包住、`conn_b` 不 commit 读不到修改、自己连接读自己未提交的改动不是脏读（要用另一个连接）、`FOR UPDATE` 后立刻 commit 锁提前释放 |
| 2026-10-14 | 10 N+1 Problem | 6 练习全通 + 代码 Review，学习项 10 完成；新建练习库 n1_practice_db。<br>**核心概念**：懒加载 lazy="select"（访问 .todos 那一刻才发 SQL）、N+1=1+N、selectinload 2条（IN 批量）/joinedload 1条（LEFT JOIN）、`.unique()` 按主键去重（JOIN 后 9 行→3 对象）、多对一用 joinedload 不用 unique、聚合 func.count+group_by 是第三条路（零对象构造）。<br>**探底两题全错**：以为 user.todos 不发 SQL、以为 10 用户是 2 条（实为 11 条）。<br>**踩坑**：`session.get(User)` 忘传主键（学习项 6 的 get 特例忘了，用户明说"不记得了"）、`kk = []` 装 dict（学习项 9 同款 shape 错）、不会列表推导式写 `[t.title for t in u.todos]`、<br>漏 `.all()` **3 次**（练习3/练习5/学习项6 的 top）、练习5 一行三错（SyntaxError 元组缺括号 + AttributeError Todo 无 name + `t.user` 对象没取 .name）、<br>只 print 不 return 导致"实际 None"、字典推导式 `{name: cnt for rows, cnt in rows}` 名字对不上 NameError、全角 `！` 命令跑不起来。<br>**Review 三点**：`.all()` 习惯、`kk`→`result` 命名、长行拆「构造/执行」两步 |
| 2026-10-20 | 阶段项目 PostgreSQL Todo API（Task 1）| 续上 10-15 开的头（database.py 三个 TODO 全空）。<br>**本轮目标**：engine / SessionLocal / get_db 写通，`python database.py` 测试全绿 |
| 2026-11-02 | 阶段项目 PostgreSQL Todo API（Task 1 复跑 + Task 2 + Task 3）| **Task 1** 复跑测试全绿（engine / SessionLocal / get_db + 连接归还）；<br>**Task 2** models.py 测试全绿。<br>**核心概念**：`mapped_column` 管列、`relationship` 管属性，两者平级**不能嵌套**；`back_populates` 填**对面类里的属性名**（User.todos→"user"，Todo.user→"todos"）；`ForeignKey("users.id")` 填**表名.列名**（数据库世界），类名 User 是 Python 世界。<br>**踩坑**：`mapped_column(relationship(...))` 套娃**连踩 2 次**（先 Todo 后 User，改了这边坏那边），最后直接给出正确代码；探底问 back_populates 时答"不知道"，提示 owner 例子才猜中；`ForeignKey` 里 users 为何不是 User 一度不理解。<br>**Task 3 Alembic**：alembic init → alembic.ini 填 URL → env.py 里 `from database import Base` + `import models`（关键：不 import 模型 metadata 为空）+ `target_metadata = Base.metadata` → <br>autogenerate 检测到 users/todos 两张表 → upgrade head → psql 验证 3 张表（含 alembic_version）。<br>**验证「差异驱动」**：不改模型再 autogenerate 得到空迁移（此 test 迁移已删）。`Detected sequence ... assuming SERIAL and omitting` = PG 自增序列噪音，ONLY `Detected added ...` 才是有差异。<br>**Task 4 schemas + CRUD**：三层模型（ORM/请求/响应）、`from_attributes`、`Depends(get_db)`、`add/commit/refresh`、`db.get`、`select + where + scalars`、`model_dump(exclude_unset=True)`、404/201/204。<br>**踩坑**：`db.get(models.User, user_id)` 用了不存在的变量（被测试块全局 user_id 掩盖成 FK IntegrityError，应用 `payload.user_id`）、`db.refresh()` 忘传对象、<br>列表查询无条件 where（`== None` 编译成 IS NULL → 空列表，应 `if x is not None`）、`if done:` 把 False 当没传、`Field()` 空壳/漏 min_length、`if user in None:` TypeError。<br>测试全绿后做了代码 Review + 清理 TODO/行尾空格；uvicorn 启动 + curl 走通 10 步全流程（含 404/204/二次删除/exclude_unset 验证），数据已清理 |
| 2026-10-13 | 9 Normalization | 5 练习全通 + 代码 Review，学习项 9 完成（9/7 开了头，隔 5 周续上）。<br>**核心概念**：1NF 原子、2NF 部分依赖（真子集，前提是复合主键）、3NF 传递依赖（A→B→C 且 B 非主键）、复合主键=唯一标识一行的最小列组合。<br>**最大问题：嵌套结构「拿错层」栽了两次** —— 练习3 `for d in deps` 把 key 当决定列；练习1 `rows.items()` 把 list 当 dict，且同一行连卡 3 次（三次都只改变量名没改方法）。<br>**其他踩坑**：`return d` 返回字符串非 list、`[list(key)]` 多套一层、`key=[]` 配 `.add()`、Review 三点（命名 key / 循环内 set(pk) / 该用 .items()）|
| 2026-11-04 | 11 JWT | 6 练习全通 + 代码 Review，学习项 11 完成。<br>**核心概念**：Session 有状态 vs JWT 无状态、Header.Payload.Signature（payload 只是 Base64 明文）、HMAC 签名防篡改（安全押在密钥上）、exp 是时间点不是分钟数、Access(15min)/Refresh(30天) 双 token、httpOnly cookie（JS 读不到，浏览器自动带）、服务端 store 存 refresh 实现吊销。<br>**探底**：token 存 cookie + axios 拦截器答对；Session vs JWT 不知道；改 payload 是否生效答错「会的」；服务器重启不掉线、logout 后旧 access 仍可用答对。<br>**踩坑**：`exp` 传分钟数导致 1970 年过期、`algorithm` vs `algorithms`、`datetime.now(timezone)` 传类、`timedelta(day=)` 单数、<br>`type` 写成 `"refresh_token"`、dict 重复 key `access_token` 静默覆盖、`payload.type` dict 点访问（第 2 次）、`return JWTError` 当 raise（第 2 次）、<br>`create_refresh_token(uid, "refresh")` 把 role 传成字面量（测试未覆盖 role，用户主动质疑才发现）。<br>**Review**：长行拆 payload、错误消息具体化、引号统一 |
| 2026-11-05 | 13 passlib + bcrypt | 6 练习全通 + Review，学习项 13 完成（用户要求先 13 后 12，因 12 登录要用密码验证）。<br>**探底**两题全答「不知道」→ 直接讲。<br>**核心**：哈希≠加密（指纹类比、单向）、彩虹表/离线爆破、盐随机唯一且不保密（防预计算、不防拖库）、cost=2^n 故意慢、哈希串 `$2b$12$22位盐+31位摘要`、verify 从哈希取盐重算、needs_update 支持 cost/算法迁移、依赖锁版本（passlib 1.7.4 与 bcrypt 5 不兼容 → 固定 bcrypt 4.0.1）。<br>**踩坑**：练习3 `.slice()` JS 写法、`split("$")` 开头空串导致下标整体错位、dict 重复 `version` 静默覆盖、cost 未 int；练习6 `verify` 返回值丢失 → 错误密码返回 True（测试全绿掩盖，复现后修复）、裸 `except:`；接口的 `verify` 检查题全答对。<br>**Claude 自己的错误**：测试期望值盐/摘要长度手写成 24/29（应为 22/31），已用真实数据修正。<br>练习 5 手写解析→讲解后改用 `needs_update` |
| 2026-11-09 | 12 FastAPI OAuth2 | 5 练习全通 + Review，学习项 12 完成。<br>**探底**：token 放哪答「payload」（混淆 token 内部结构与请求位置）、公共逻辑机制答「中间件」（方向对机制错）、为何不放 query 答「不知道」。<br>**核心**：`Authorization: Bearer`、Bearer 协议、URL 是日志/Referer 泄露点、Depends 链 vs 中间件（中间件跑在路由匹配前 + 无法注入 user + 不参与 Swagger）、<br>`OAuth2PasswordRequestForm` 收 form 不收 JSON（前端要 URLSearchParams）、响应 `access_token`+`token_type`、<br>401 必带 `WWW-Authenticate: Bearer`、401 vs 403、三种失败统一提示、双向 type 校验（access 防 refresh 冒充、refresh 防 access 换取）、router 级依赖默认安全、`tokenUrl` 给 Swagger。<br>**踩坑**：`db.get(username)` 用错 key（key 是 id）、漏密码校验、**dict 点访问 4 次**（`u.username`/`user.id`/`current_user.id`/`user["user_id"]`）、<br>练习4 只做了路由级依赖 + 新建 APIRouter 未赋值 + `include_router(router, APIRouter)`、<br>练习5 复制练习2 后 `body` 未取 `.refresh_token`、type 仍写 access、用 claim 判用户存在、`create_refresh_token` 当 access、漏传 role（测试全绿但 admin 会被降级）。<br>**环境**：缺 `python-multipart` 报 RuntimeError，已安装。<br>**Review**：提取 `auth_error()` 函数、去 else、`from None`、缩进/残留 TODO。<br>附带讲了 Python dict `.` vs `[]` 与 JS Map/普通对象命名空间的区别 |
| 2026-11-11 | 14 CORS | 5 练习全通，学习项 14 完成。<br>**核心概念**：同源策略=浏览器拦（请求照发响应照回，浏览器拦 JS 读）、Origin=协议+域名+端口、简单请求=传统表单能发的（GET/HEAD/POST+三种 content-type）→ 直接发、非简单请求（JSON/PUT/DELETE/Authorization）→ 先 OPTIONS 预检、<br>allow_methods/allow_headers 默认只有 GET/空必须显式写、allow_credentials=True 时 allow_origins 不能 *（evil.com 可带 cookie 冒充）、allow_origin_regex 正则放行动态端口。<br>**探底**两题答对（application/json 触发预检、credentials 危险点）。<br>**踩坑**：练习1 三 bug——`method in ["get"]` 大小写敏感（"GET" 不命中）、`headers in [安全头]` 是"整个列表在不在"而非"每个元素"、`content_type or ...` 短路放行 json 且 None 被误拦；<br>练习2 忘 `return app`（**忘记 return 第 N 次**，AttributeError NoneType）；练习5 参数名 `allow_origins` vs `allow_origin_regex` 搞混 + raw 字符串 `\\d` 双反斜杠（docstring 里 `\\` 渲染才成 `\`）。<br>**主动提问**：「not in 后面一会 () 一会 {}」→ tuple vs set vs list 概念模糊，空 `{}` 是 dict 不是 set |
| 2026-11-11 | 15 HTTPS / SSL/TLS | 3 个练习全通，学习项 15 完成。<br>**核心**：HTTPS 在 TLS 上承载 HTTP；TLS 提供机密性、完整性、服务器身份认证；<br>证书关联域名和公钥，客户端检查主机名、有效期和 CA 信任链，并验证服务器持有对应私钥；握手协商连接密钥，后续用对称会话密钥保护应用数据；证书有效不代表业务可信；<br>FastAPI 部署常由反向代理/负载均衡器终止 TLS。<br>**探底**起初以为 HTTPS 只加密、证书用途和完整性校验不清楚；讲解后能区分证书/非对称密码学与会话密钥/对称加密，并判断过期证书和不受信任链应拒绝。<br>**练习坑**：写 `!expired`（JS 写法）触发 Python SyntaxError，改为 `not`；先用单一复合条件，所有失败都落到 `hostname_mismatch`，后改成按验证优先级逐项提前返回；练习3握手列表一次写对。<br>**Review**：嵌套条件改为 guard clauses，长列表拆行。<br>**补充准确性**：练习握手顺序是概念模型，不是 TLS 1.3 精确消息序列；TLS 1.3 在 ClientHello/ServerHello 的 key_share 阶段已进行密钥协商，证书签名（CertificateVerify）与 Finished 用于认证和确认握手/密钥，之后才进入应用数据保护。 |
| 2026-11-11 | 阶段项目 · 认证 Todo API | 5 个 Task 全部完成，第三阶段收尾 ✅。<br>新建 `auth_todo_db` + 项目目录。<br>**核心**：User 加 `password_hash`（String(255) 为算法迁移留余量）；security.py 拆成密码/JWT 两组纯函数；TokenPair + RefreshRequest；<br>`TodoCreate` 删掉 `user_id`（IDOR 防御，身份从 token 来）；`OAuth2PasswordBearer` + `get_current_user` 依赖链；<br>单条操作 SQL 同时带 `id` 和 `user_id`，越权统一 404；PATCH 用 `exclude_unset` + `setattr` + commit（Unit of Work）。<br>35 条 TestClient 测试全绿 + uvicorn/curl 端到端 8 步验证（伪造 user_id 被忽略、refresh 冒充 access 401、401 带 WWW-Authenticate）。<br>**探底**答对「token 放请求头」「user_id 不让客户端传」。<br>**踩坑**：`String(100)`、`arget_metadata`、`"refesh"`、`decode_token` 四连错（不查 type=安全漏洞 / `raise ("401")` 字符串 / `except JWTError` 把过期异常降级 / algorithms 传字符串）、<br>`Field(1, max_length=120)` 把 default 当 min_length、注册路由 select 构造当执行 + 逻辑反 + `payload["password"]` + `db.add(dict)` + `db.refresh()` 缺参 + `uaername`、<br>登录条件三次才对（`user is not None or verify` → 缺 `not`）、PATCH 没用 payload 导致 200 但没更新。<br>**主动提问**：String(255) 为何不是 60、encode 的 algorithm 为何是字符串、函数怎么区分 token 无效/过期（答：异常类型）、raise 的文本能否改、`db.refresh(user)` 为何带参数、`not` 是否等于 JS `!`、为什么 `schemas.TokenPair(...)`、refresh token 为何带 user_id。<br>**笔记**见 `3认证安全/阶段项目-认证TodoAPI/notes.md`。 |
| 2026-11-12 | 16 Redis 缓存（进行中）| **练习 1**–5 完成，6–7 下次继续。<br>**环境**：brew 装 Redis 8.10.3 + redis-py 8.1.0，`brew services start redis`，练习用 db=15。<br>**核心**：缓存=空间换时间（Vue computed 类比，区别是后端要手动失效）、Cache-Aside 读路径（命中返回/未命中查库回填+TTL）、写时三策略（删缓存/更新缓存/只靠 TTL，为何是删）、**先更新 DB 再删缓存**（先删后写的翻车时间线、缓存回填竞争、延迟双删、最终一致）、Redis 只存字符串要 json.dumps/loads、缓存穿透与哨兵 `"__missing__"`（短 TTL 原因、先判哨兵再 loads）。<br>**踩坑**：练习1 参数写死成摆设；练习3 **四轮**才改对（key 无 `todo:` 前缀、读一个 key 写另一个、f-string 拼成 `todotodo_id:`、查到仍 return None、`FAKE_DB[]` KeyError、回填的是标签字符串不是 JSON）；<br>练习4 `KeyError: 999` + `delete(todo_id)` 删错 key + 冗余赋值；练习5 哨兵被 `json.dumps(None)` 覆盖成 `"null"`、命中分支漏 `return json.loads`（**测试没覆盖，测试绿≠无 bug**）、正常 TTL 写成 30。<br>**主动提问**：「命中哨兵值是什么意思」→ 重讲穿透；<br>**分歧**：用户认为内外两条 set 是两个分支 → 讲「缩进即大括号」+ 测试实际值 `"null"` 作铁证。<br>**中断点**见 `4工程化/16Redis缓存/学习进度快照.md`，笔记见同目录 `notes.md`。 |
| 2026-11-13 | 16 Redis 缓存 ✅ 完成 | 练习 6/7 完成 + Review 收尾，学习项 16 完成。<br>**核心**：Hash=一个 key 下多字段（Vue `reactive` 类比，`hset(key, mapping=dict)` 写 / `hgetall(key)` 读，值读出都是字符串，缺 key 返回 `{}`）；<br>Sorted Set=存进去就按分数排好（`zadd(mapping={name: score})` 同名更新分数，`zrevrange(key, 0, 2)` 从高到低且**闭区间**）。<br>**踩坑**：练习6 `hgetall(key, json.dumps(data))` 用读方法写 + 多传参数 + 不该再 json.dumps；练习7 `zdd` 手滑、key 写成 `'1cc'` 读写不一致；<br>**测试自己的期望值写错**（bob 150 > carol 120，期望却写成 carol 在前）——用 `redis-cli zrange ... withscores` 看现场确认用户实现正确，第 2 次出现「Claude 手写期望值错误」（首次在学习项 13）。<br>**Review**：练习1 参数写死、残留 TODO、练习4 冗余赋值、行尾空格/连续空行/单双引号/单行 if 全部清理。<br>测试 7/7 全绿。<br>**笔记**见 `4工程化/16Redis缓存/notes.md`。 |
| 2026-11-14 | 17 pytest ✅ 完成 | **练习 1**–8 全通（13 个测试）+ demo 收尾。<br>**核心**：pytest 靠命名收集（文件 `test_*.py` + 函数 `test_`，两条都满足）、assert 失败自动显示实际值、`pytest.raises(E, match=...)` 测异常、<br>fixture 用 `yield` 分准备/清理（失败也清理）、scope=function 隔离会改数据的东西、fixture 可依赖 fixture（同一实例用 `is` 验证）、conftest.py 免 import 共享、<br>parametrize 每组一个测试（for 循环第一组挂就停）、<br>monkeypatch.setattr 替换外部依赖、MagicMock 的 return_value/assert_called_once_with/assert_not_called、mock 边界只 mock 外部系统不 mock 自写纯函数。<br>**踩坑**：fixture 写进测试函数内部（fixture not found）、`FakeDB = {}` 覆盖类名、**`db.close` → `db.close()` → `db.closed` 三轮才改对（属性 vs 方法完全不知道，用户主动提问）**、<br>`monkeypatch(...)` 漏 `.setattr`（MonkeyPatch not callable）、`practice.py` 跑目录不被收集（改名 test_practice.py，显式传路径会绕过命名规则）。<br>**Review**：清理模板注释、PEP8 空行/import 分组。<br>**笔记**见 `4工程化/17pytest/notes.md`。 |
| 2026-11-14 | 18 httpx + pytest ✅ 完成 | **练习 1**–10 全通（12 个测试）+ Review。<br>**核心**：TestClient 基于 httpx + ASGI transport，进程内直接调用 app，**不经过网络、不用起 uvicorn**，但路由/校验/依赖注入/中间件全是真的；`client.post` 除 url 外全是 keyword-only，`json=` 发 JSON、`data=` 发 form；<br>`app.dependency_overrides[get_store] = lambda: store` 替换依赖（key 必须是函数对象、值必须可调用、`yield` 后 `clear()`，因为 app 是单例）；真实项目用独立测试库 + create_all/drop_all + 每测试 rollback；<br>204 无 body 不能 `r.json()`；422=验证层（缺字段/必填头），401=认证失败；`getattr(obj, name)` 只取属性，第三个参数是兜底默认值，调用要 `getattr(client, method)(url)`。<br>**踩坑**：`return Store` 返回类不是实例、override 给实例（not callable）、清理写成 `= None`、`r.josn` 拼写 + 少括号、`client.post(url, dict)` 位置参数 TypeError、练习 7 漏 DELETE 步骤 + `/todo/1` 少 s 导致「404 假阳性（测试通过≠行为正确）」。<br>**Claude 出题错误**：`Header(...)` 必填导致缺头返回 422 而非 401，已改 app.py 为可选头 + 主动 401。<br>**Review**：`r.json()` 复用为 body、引号/空格/空行、隔离测试补状态码断言。<br>**笔记**见 `4工程化/18httpx-pytest/notes.md`。 |
| 2026-11-15 | 19 Nginx ✅ 完成 | **练习 1**–5 全通（12 条断言）+ Review。<br>**环境**：brew 装 nginx 1.31.8，练习目录 `4工程化/19Nginx/`（app.py 回声服务 + static + nginx.conf + check.py 自动起 2 个 uvicorn 和 nginx 跑断言）。<br>**核心**：uvicorn=监听端口的服务器、FastAPI=ASGI 可调用对象，同进程共存；正向代理替客户端出头 vs 反向代理替服务器出头（判断标准：代理谁）；<br>Nginx 五层结构 main/events/http/server/location；`proxy_pass` 末尾带 `/` 剥前缀（`/api/hello`→`/hello`）；`proxy_set_header Host/X-Real-IP/X-Forwarded-For`（XFF 用 `$proxy_add_x_forwarded_for` 追加不覆盖）；<br>upstream 默认轮询、必须写在 http 块；location 优先级 `=` > `^~` > 正则（按书写顺序）> 最长前缀；`try_files $uri $uri/ /index.html` = Vue Router history 模式生产必备。<br>**探底**：Vite proxy 答对（补充是 dev server 转发、同源所以没 CORS）；跳过「为何 uvicorn 前要有 Nginx」转而**主动提问 uvicorn 是什么**；检查题「uvicorn 崩了 app 还在吗」答成「uvicorn 不知道谁在监听」→ 纠正监听者就是 uvicorn；正/反向判断标准答对。<br>**踩坑**：练习 4 `serve` 拼写 + `upstream{...};` 多分号；<br>**练习 5 三轮才过**——`return "文本"` 裸字符串不合法、`return 200 "..."` 缺分号（报错行号漂到下一行 `}`）、`location /img` 没加 `^~` 被 `~* \.png$` 抢走、响应体写成正则表达式本身。<br>**Review**：清理过时 TODO 注释、`/img`→`/img/`；指出正则抢 `/api/xxx.png` 的生产隐患。<br>**笔记**见 `4工程化/19Nginx/notes.md`。 |
| 2026-11-18 | 阶段项目 工程化 Todo API · Task 1 ✅ 完成 | 新建 `eng_todo_db`，<br>**1A** `config.py`（os.getenv + 默认值 + importlib.reload 测试）/ `database.py`（从 config 读 URL）→ <br>**1B** `models.py` 加 `password_hash`、`schemas.py`（72 = bcrypt 上限）、`security.py` 密钥从 config 读、Alembic 建表（`alembic_version = aa893607ca00`）→ <br>**1C** 拆包：`deps.py`（`auth_error` 返回异常对象、`get_current_user` 校验 type=access）、`routers/auth.py`、`routers/todos.py`（所有权 404）、`main.py` 组装。<br>**核心概念**：config 是依赖树根、`database.py` 不 import models 防循环、`deps.py` 避免 router 互相依赖、`db.scalar`（一条或 None）vs `db.scalars`（结果集）、`exclude_unset` 区分「没传」和「传了 False」。<br>**纠错链**：裸 `id`=内置函数静默 False、裸 `user_id`=NameError → 语句构造没赋值 `db.scalars(select)`=ArgumentError → `scalars` 当单条=`ResponseValidationError` → <br>dict 直接 for=`too many values to unpack`（缺 `.items()`）→ `update_todo` 漏 404 判断=`setattr(None, ...)` → `delete_todo` 仍用 `scalars`=`UnmappedInstanceError`。<br>**Claude 的锅**：练习 docstring 伪代码漏写 `models.Todo.` 前缀，误导用户照抄。<br>**Review**：`smtp`→`stmt`、`create_todo` 手工构造 TodoRead 改为 `return todo`、行尾空格。<br>**追加 Review**：登录/刷新改 `return dict`（`token_type` 由 response_model 默认值补）、抽出 `_get_owned_todo`、409/404 统一用 `status` 常量、关键字参数空格、注册加 `IntegrityError` + `rollback` + `from None` 并发兜底；注册提示拼写 `useranme alerady`（测试只断言状态码，未覆盖 detail）。<br>**主动提问**：① 声明了 `response_model` 为什么还要 `return` 构造对象 → 回答「response_model 只校验/序列化/出文档，不生产数据」；<br>② `=` 空格规则 → 绑定名字加空格、关键字参数不加、有注解的默认值加。<br>**笔记**见 `4工程化/阶段项目-工程化TodoAPI/notes.md`。 |
| 2026-11-23 | 阶段项目 工程化 Todo API · Task 2 ✅ 完成 | 续上次（cache.py 已写好 12 断言全绿但路由未接）。<br>本轮把缓存接进 `routers/todos.py`：单条/列表读路径 Cache-Aside、三种返回值（CACHE_MISS/None/dict）、写路径先 commit 再删缓存（POST 删列表、PATCH/DELETE 删单条+列表）。<br>**探底**：三种返回值处理全对；PATCH 后要删列表 key 猜到了但**说不出原因** → 补讲「删所有装过这条数据的 key」。<br>**纠错链**：`elselif`（还专门问正确拼写）→ `cache = cache.get_json(key)` **变量名覆盖模块** → `elif cache is None` 哨兵分支死代码 → `db.get(todo_id)` **丢了 user_id = IDOR**（用户跳过提问，Claude 直答）→ ORM 对象塞 Redis（TypeError）→ 末尾 `return cache_todo` 分叉不闭合。<br>用户明确要求「直接把代码写好」后 Claude 完整实现并逐行讲解。<br>端到端 11 步全绿：回填 ttl=300、PATCH 双删、B 读 A 的 404+哨兵 ttl=60、DELETE 双删、空列表 `[]` 也进缓存（验证不能用 `if cached:`）。<br>**Review**：待抽 `_find_owned_todo` 消除重复查询。<br>**笔记**见 `4工程化/阶段项目-工程化TodoAPI/notes.md` Task 2 段。 |
| 2026-11-23 | 阶段项目 工程化 Todo API · Task 3 ✅ 完成 | **测试体系** `tests/`：conftest（env 在 import 前设置 → eng_todo_test_db + Redis db14；prepare_database session 建表；clean_data 每测试 TRUNCATE todos + flushdb；client 覆盖 get_db；auth/other_auth session 注册一次；db_session 直连测试库）。<br>32 个测试全绿（smoke 4 / auth 8 / todos 9 / cache 11）。<br>**关键知识点**：TestClient=进程内集成测试；依赖覆盖；fixture scope 冲突（session 的 auth 依赖 users 不能被每测试清掉 → 只 TRUNCATE todos）；<br>证明缓存命中的手法=绕过 API 直接改库再看 API 返回旧值；空列表 [] falsy 也要算缓存命中；`python -m pytest` 才能把 cwd 加进 sys.path。<br>用户明确说不想学怎么写测试，只要求看知识点。<br>**笔记**见 `4工程化/阶段项目-工程化TodoAPI/notes.md` Task 3 段。 |
| 2026-11-23 | 阶段项目 工程化 Todo API · Task 4 ✅ 完成 | 用户自己写 nginx.conf（我提供 TODO 骨架 + check.py 验证脚本）。<br>**配置**：upstream todo_api 双实例 8001/8002、location /api/ `proxy_pass http://todo_api/`（尾斜杠剥前缀）、三件套 proxy_set_header、location / `try_files $uri $uri/ /index.html`。<br>12 项断言全绿（静态 4 / API 转发 5 / 头透传 3 / 轮询 1）。<br>**纠错**：**分号漏了 4 次**（每次 nginx 报错行号都漂到下一行，规律「报错行的上一行」）；`ocation` 拼写；proxy_pass 指 8000（没人监听 + upstream 失效）；三件套全缺；<br>`try_files index index.html` 参数错（`index` 当文件名、缺前导 `/`）；**头名写成 X-Request-IP**（后端读 x-real-ip，HTTP 头名大小写不敏感但名字是契约）。<br>**笔记**见 `4工程化/阶段项目-工程化TodoAPI/notes.md` Task 4 段。 |
| 2026-11-23 | 阶段项目 工程化 Todo API · Task 5 ✅ 完成 · 第四阶段收尾 ✅ | 新增 `.github/workflows/project-ci.yml`：services postgres:16 + redis:7（health check 等就绪）、env 指向容器、ruff lint 前置、pytest 32 测试。`requirements.txt` 锁版本。<br>**关键修正**：conftest 把 env 从强行覆盖改为 `setdefault` —— 否则 CI 的 DATABASE_URL 被盖成本机 socket 必挂；ruff F401 用 `# noqa: F401` 标记 side-effect import。<br>本地 lint+测试全绿后 push，GitHub run 45178185293 全部步骤 success（34 秒）。<br>第四阶段 5 个学习项 + 阶段项目全部完成。 |
| 2026-11-15 | 20 CI/CD ✅ 完成 | **练习 1**–4 完成，GitHub 真实运行 CI #1 全绿（test ✅ deploy ✅）。<br>**核心**：CI=push 自动拉代码/装依赖/lint/test/build；CD 的 Continuous Delivery（自动到可发布，人工上线）vs Continuous Deployment（全自动），Vercel 默认属于后者；<br>GitHub Actions 模型 workflow→job→steps，runner 是 GitHub 临时 Linux VM、用完即销毁，所以部署要用 SSH/镜像/self-hosted runner；steps 顺序执行且隐式 `if: success()`，某步失败后续跳过，`needs: test` 等的是成功，失败则下游 skipped；`if: always()/failure()`、`continue-on-error` 是反例开关；<br>`uses` 用 action（必须带 @版本）、`with` 传参、`run: \|` 写多行脚本；`${{ }}` 表达式、`secrets.XXX` 未配置时为空字符串不报错。<br>**探底**：CI 跑在 GitHub 的 Linux 机器答对；CI/CD 定义全不知道 → 直接讲；Vercel 自动上线判为 Deployment 答对；检查题「step3 失败 step4/deploy 会不会跑」答「不会，不知道为什么」→ 补隐式 success 语义。<br>**踩坑**：**打开 check.py 当练习文件找不到 on**（路径混淆）；练习 1 写成 `on: push, pull_request, workflow_dispatch` 被当成一个字符串；练习 2 `with:` 和 `-` 对齐导致 `expected <block end>` + `with: python-version: ...` 同行嵌套 key；<br>用户明确要求直接给答案 → Claude 写完整份并逐段讲解。<br>**Claude 自己的 bug**：`check.py --wait` 在首个 run 出现前直接返回，已修。<br>**验证方式**：公开 API 轮询 `check.py --remote --wait`，无需 gh/token。<br>**笔记**见 `4工程化/20CICD/notes.md`。 |
| 2026-11-24 | 21 Docker ✅ 完成 | 两个练习全绿（练习 1 Dockerfile 5 项断言，练习 2 compose 7 项断言）。<br>**核心**：镜像只读层 + 容器可写层（写时复制）、**build 与 run 是分界线**（Dockerfile 的 RUN 进镜像，exec 手敲进可写层且删容器即失）、`-p 宿主机:容器` 与 `0.0.0.0`、<br>Dockerfile 六行顺序 + 两次 COPY 的缓存收益（实测改代码后 0.0s vs 17.7s）、`--no-cache-dir`、`.dockerignore`（`.env` 分层后删不掉）、<br>compose 服务名=内网 DNS、`depends_on: condition: service_healthy`（启动≠就绪）、命名卷 `down` 留数据 / `down -v` 清空。<br>**探底**：Q1「直接 docker 启动」（项目根本没有 Dockerfile）、Q2 镜像/容器/VM「不知道」。<br>**纠错**：误以为容器里 pip install 会进镜像（答「会的」）→ 主动追问「已装依赖和可写层怎么一会在一会不在」→ 讲清时机差异；误以为容器里 localhost 能连本地 PG（「应该可以吧，容器也会安装 pg 的」）→ 讲一容器一职责 + 服务名。<br>**练习 1** 用户独立一次通过；练习 2 写了 `build ./app`、裸 `ports` 两处 YAML 语法错误后要求 Claude 写完整版。<br>**环境**：Docker Hub 直连 DNS 污染偶发 i/o timeout（重试可过）。<br>**笔记**见 `5架构设计/21Docker/notes.md`。 |
| 2026-11-27 | 22 Celery + Redis ✅ 完成 | **练习 1**–6 全绿（eager）+ `check.py` 真实 worker 16 项全绿。<br>**核心**：`async def` ≠ 后台任务（async 是进程内等待时切走，Celery 是交给另一拨进程）；broker（Redis db0）/ producer（`.delay`）/ worker（`--pool=solo`）/ result backend（Redis db1）；<br>进程隔离 → 参数必须 JSON 可序列化、worker 自建 Session、传 id 不传 ORM 对象；`.delay` 只投递返回 `AsyncResult`，`.id` 是运单号，worker 没起也不报错只是 PENDING；<br>`AsyncResult(task_id, app=app)` 要 app 是因为 backend 地址/序列化配置在 app 里；PENDING 三义（排队中 / 不存在 / worker 没起）；FAILURE 异常存 backend、`get(propagate=)`、`.traceback`；<br>retry 不是循环而是重新投递，`bind=True`、`self.request.retries`、`raise self.retry`，每次重试是全新执行局部变量不保留；默认执行前 ack，`acks_late=True` + 幂等；<br>beat 是第三个进程只投递不执行、生产只跑一个实例，`crontab(minute="*/5")`；eager 模式绕过 broker/worker 只验逻辑，真实行为看 check.py。<br>**探底**：Q1 不会 → 直接讲；Q2 方向对 → 补 ack 语义；`todo_id` 答对。<br>**踩坑**：练习1 任务体里写 `add.delay` 套娃且无 return；练习5 `tsak_id` 拼写、`return AsyncResult` 对象（500）、`celery.result.AsyncResult` NameError；<br>练习4/6 明确说不会 → 用户要求下 Claude 直接写答案并逐行讲解。<br>**Claude 的锅**：测试脚本在接口返回 null 时 `body.get` 崩溃（已修 `(resp.json() or {})`）、check 序列化用例参数个数不对先报 TypeError（改用 `fail_task.delay(object())`）、eager 结果默认不写 backend 需 `store_eager_result=True`。<br>**Review**：GET 失败任务返回 `error` 字段（直接返回 Exception 会序列化 500），check.py 补 4 项 API 断言（16 项全绿）。<br>**笔记**见 `5架构设计/22Celery/notes.md`。 |
| 2026-11-27 | 23 Monolith vs Microservices ✅ 完成 | 5 练习 21 项断言全绿。<br>**核心**：微服务是**部署形态**不是技术，三判据（独立部署 / 独立库 / 网络调用）；`deploy_units>1 + 共库` = **分布式单体**（两头坏处都占），极端版 nanoservice；<br>数据边界是最难的部分——不能 JOIN（技术上跨实例 + 设计上表结构变公共 API），绕法 API 组合 / 冗余 / 读模型 / BFF，**N+1 换到网络层**（批量接口一次拿、`.get` 降级）；微服务解决**组织问题**（发版阻塞 / 独立扩容 / 故障隔离），不解决烂代码（Conway's Law）；拆的信号 vs 伪信号；<br>**纵向按业务能力切**，横向按 controller/service/dao 切把「分层当边界」；演进 Modular Monolith → Strangler Fig，不大爆炸重写；**进程隔离（uvicorn+Celery worker）≠ 微服务**，Redis/Nginx 是基础设施。<br>**探底**两题全「不知道」→ 直接讲。<br>**检查题**：判据（改一处全量部署）、A/B 方案坑、代码乱 vs 发版阻塞、进程隔离全答对；<br>**切服务那题切法对但理由退回横向思维**（「因为都有独立 dao/controller/service」→ 纠正：那是结果不是依据，真正理由是业务能力/数据所有权/变更原因/能独立发版）；横切那题答「不知道」但自己正确说出请求路径 gateway→controller→service→dao，被点破「每个箭头都变成 HTTP」。<br>**练习**：用户只写练习 1（嵌套 if 逻辑正确，Review 建议拍平 guard clause），2–5 要求 Claude 写并逐行讲解（`any` + set 成员判断、`get(key, False)` 可选字段、集合推导去重 + 一次批量 + 拼装、原地修改 + 幂等）。<br>**课后追问**：容器字面量 `{a,b}` 是 set / 空 `{}` 是 dict（第 2 次卡住，第 14 项 CORS 也问过）；`all([])` 为 True 的真空真 + AND/OR 单位元；`{x for ...}` 集合推导式；<br>**混淆「调用次数」与「单次请求里的 id 数量」**（以为 list 写法会多调几次接口，实为参数里重复 id 变多，1000 条 → 1000 个 id 撞 `max_ids`）。<br>**笔记**见 `5架构设计/23MonolithVsMicroservices/notes.md`。 |
| 2026-11-28 | 24 Database Indexes ✅ 完成 | 8 练习全绿（连跑两次可重复）。<br>**环境**：`index_practice_db` + `big_todos` 100 万行（user_id 1..10000 每人 100 行、done 99 万 true / 1 万 false）。<br>**核心**：B-Tree 矮胖（百万行 3~4 层）、索引存列值+行位置要回表、主键/UNIQUE 自动建索引；<br>EXPLAIN ANALYZE 关键指标（cost / rows 估算 vs actual / width / actual time / loops / Filter 与 Rows Removed / Index Cond / Buffers / Planning vs Execution）；**loops 是每次循环平均值，总行数 = rows × loops**（用户答 2500，正确 500）；<br>选择性（done=true 99% → Seq Scan 54.9ms，done=false 1% → Index Scan 9.1ms）；复合索引最左前缀；函数包裹列失效；ORDER BY LIMIT 27.7ms→0.07ms。<br>**实测**：user_id=42 建索引 42.6ms→0.15ms。<br>**应用题纠错**：列表 `WHERE user_id=? AND done=false ORDER BY created_at DESC LIMIT 20` 用户答「done 建部分索引 + created_at 建索引」，漏了 user_id 且两条单列索引无法提供排序 → 正确是一条部分复合 `(user_id, created_at DESC) WHERE done=false`，等值列在前、排序列在后、常量进 WHERE。<br>FK 列不自动建索引（项目 `todos.user_id` 缺索引）；单条 `id+user_id` 主键够用；删用户需要 `todos(user_id)`。<br>用户中途质疑「这章没应用」，用分页列表 / FK 索引 / 唯一查询 / 后台状态扫描 / 线上慢查询排查 + 不该建索引的场景回应。<br>**笔记**见 `5架构设计/24DatabaseIndexes/notes.md`。 |
| 2026-11-30 | 25 MongoDB ✅ 完成 | 8 练习 31 项断言全绿。<br>**环境**：Docker `mongo:7` 容器 `mongo-practice`（启动前需先开 Docker Desktop）+ motor 3.7.1 / pymongo 4.20.2。<br>**核心**：文档模型（嵌套/数组、无预定义 schema、不写 `_id` 自动生成 ObjectId）；何时选 Mongo（schema 易变 / 文档聚合体 / 海量只追加 vs 强事务 / 多表 JOIN 用 PG）；<br>embed vs reference（一起读 / 一对少量 / 快照 → embed；无限增长 / 独立分页删改 / 共享实体 → reference；<br>**冗余三策略**：写时同步 `update_many` / 只存 id 二次查询 / 快照语义）；<br>motor 三件套 client/db/collection + 建对象不真连；查询操作符（数组直接写值、点路径、`$gte`、`$exists`）；更新必须 `$set`/`$push`/`$pull`/`$inc`（不带操作符会整文档替换）；<br>聚合管道 `$match` → `$group`（`$group` 只有 `_id` 分组键 + 累加器）；应用层 JOIN + ObjectId 类型一致。<br>**探底 Q1/Q2 全「不知道」→ 直接讲；后续建模三判断（标签/评论/订单快照）和选型三题（日志/提现/权限）全对**。<br>**踩坑**：练习 1 `db.inserted_id({...})` 把结果对象属性当函数、key 没加引号（讲解后第二次又写 `coc = inserted_id(...)`，直接给答案）；练习 2 漏 `await`；练习 3 函数体空 SyntaxError；`Ture` 拼写；<br>**聚合三连错**——① 重复 `_id` key 静默覆盖 + `"owner.username"` 缺 `$`（全归一组）<br>② `_id2` 报 `must be an accumulator object` <br>③ `"$done and $owner.username"` → `_id: None` 一组，<br>根因是没建立「pipeline = 多阶段、一个 dict 干一件事」的模型，用 JS `filter().reduce()` + Excel 透视表类比纠正，最后仍卡 → 直接给答案。<br>**薄弱：聚合管道需再练**；dict 重复 key 静默覆盖第 3+ 次；ObjectId 与字符串不能混查。<br>**笔记**见 `5架构设计/25MongoDB/notes.md`。 |
| 2026-12-08 | 阶段项目 实时协作 Todo · Task 5 ✅ 完成 · **第五阶段收尾 ✅** | Docker Compose 六服务编排，check_task5.py **17 项全绿**。<br>**核心**：`postgres` / `redis` / `migrate`（一次性）/ `api` / `worker` / `beat`；容器间用服务名当主机名；<br>`healthcheck` + `condition: service_healthy`（启动≠就绪）；`migrate` 跑 `alembic upgrade head` 后退出，api/worker/beat 用 `service_completed_successfully` 等它，保证建表先于业务进程；<br>宿主机端口避开本机 5432/6379 → 5433/6380；Dockerfile 六指令 + 层缓存，单镜像打四个 tag（多服务只差 command）；env 用 YAML 锚点 `&app-env` / `*app-env` 复用。<br>**端到端验证**：六服务状态 → API → 注册/建清单/建到期 todo → 通过真实 broker 投递 `scan_due_todos` → 宿主机订阅容器 Redis(6380) 收到 reminder → 容器 PG 里 `reminded=true`。<br>**踩坑**：Dockerfile `COPY requirements.txt` 缺目标路径；<br>`docker compose up --build` 在中文路径报 `failed to dial gRPC ... x-docker-expose-session-sharedkey ... non-printable ASCII characters` —— Compose v5 的 **bake** 在非 ASCII 路径下的 bug（普通 `docker build` 对照实验正常），<br>绕过：`docker build -t todo-api .` + `docker tag` 四个镜像 + `docker compose up -d --no-build`。<br>**项目笔记**见 `5架构设计/阶段项目-实时协作Todo/notes.md`。 |
| 2026-12-08 | 阶段项目 实时协作 Todo · Task 4 ✅ 完成 | Celery 到期提醒，check_task4.py **12 项全绿**。<br>**核心**：Beat 每 60 秒投递 `scan_due_todos`，worker 独立进程执行；查询四条件 `done=false / reminded=false / due_at 非空 / due_at<=now`；<br>**先标记 reminded=True + commit，再逐条 publish_event("reminder")** —— 先发后提交会下一轮重复提醒；<br>worker 拿不到 API 进程的 WS 连接，只能走 Redis Pub/Sub（复用 Task 3 的桥）；`TodoRead.model_validate(...).model_dump(mode="json")` 先攒进 payloads，commit 后逐条发；Session 用 try/finally 关闭。<br>**踩坑**：第一版把循环变量残留到最后一条，多条到期只发一条；空列表时 `todo` 未定义 → `UnboundLocalError`；<br>缺 `return`（count=None）；缺 finally；发布时又对已转好的 dict 做了一次 `model_validate`（多余，已清理）。<br>检查用 `task.apply()` 同步执行（不启 worker），验证首次 1 条、二次 0 条、三条 reminded 状态正确。 |
| 2026-12-08 | 阶段项目 实时协作 Todo · Task 3 ✅ 完成 | WebSocket 实时同步，check_task3.py **17 项全绿**。<br>**核心**：WS 端点 `accept()` 先行 → query token 验签 → `list_members` 成员校验，失败 `close(1008)`（先 accept 才能把关闭码传给客户端）；<br>ConnectionManager `rooms[list_id]`，broadcast 遍历 `list()` 拷贝 + 单连接失败 `except Exception` 隔离并 disconnect；<br>HTTP 不直接调 manager，统一 `publish_event` → Redis 频道 `collab:events` → 每进程 `start_listener`（lifespan 启停）→ `broadcast_to_room`，单进程也走同一条链路，Task 4 的 Celery 直接复用；<br>事件契约 `todo.created/updated/deleted`，commit 之后发布，ORM 用 `TodoRead.model_validate(...).model_dump(mode="json")`。<br>**踩坑**：TODO1 connect 与端点**双 accept** → `RuntimeError: Expected ASGI message ... but got 'websocket.accept'`（用最小实验复现）；`ws.remove()` 不存在（应复用 `disconnect`）；<br>裸 `except:` 会吞 `asyncio.CancelledError` 导致关闭卡住；`conns.len()`（JS 思维，应 `not conns`）；<br>事件类型写成 `todo.update`（契约是 `todo.updated`）；`return await websocket.close(...);` 行尾分号。<br>**修法**：accept 归端点，manager.connect 只登记房间。 |
| 2026-12-08 | 阶段项目 实时协作 Todo · Task 2 ✅ 完成 | 清单/成员/todo 共 9 个接口 + 3 个索引，check_task2.py **44 项全绿**。<br>**核心**：权限两层 `get_member_list`（非成员 404，不泄露存在性）/ `get_owner_list`（成员非 owner 403）；设计 A 让 GET /lists 只需按 user_id join 成员表；<br>创建清单 `add → flush（拿 todo_list.id）→ 插 owner 成员行 → commit`；todo 嵌套路由 + `_get_todo(id, list_id)` 防 IDOR；<br>`db.scalar`（单条）vs `db.scalars().all()`（结果集）；联合主键 `db.get(ListMember, (list_id, user_id))`；`exclude_unset` 区分「没传」与「传 null」；<br>**索引**：`list_members(user_id)` 补最左前缀、`todos(list_id)`、到期部分索引 `WHERE done = false AND due_at IS NOT NULL`。<br>**用户主动提问**：get_member_list 干啥（用 Vue 路由守卫类比）、join 语句看不懂（用 join 后的临时大表逐行推演）、「清单 id 和 owner_id 一匹配就行」（混淆 owner 与成员，用 Bob 被拒反例讲）、「直接查所有有我的清单」（区分单张 vs 全部）。<br>**踩坑**：TODO1 漏 `return`；TODO2 try/except 把自己抛的 403 吞成 404 + 裸 `except`；<br>TODO3 `list_id = db.flush()`（flush 返回 None）；TODO4 `db.scalar(stmt).all()`（应为 `scalars`）；TODO7 列表推导卡住；<br>TODO11 `db.refresg`、TODO12 `stmt.shere` 拼写；<br>索引名少 s；`__table_args__` 单元素漏逗号 → `ArgumentError: must be a tuple`；Todo 类两个 `__table_args__` 后者覆盖前者。<br>迁移 `eaf5e36ee79d`（3 个索引，部分索引带 postgresql_where）。 |
| 2026-12-04 | 阶段项目 实时协作 Todo · Task 1 ✅ 完成 | 新建 `collab_todo_db`，`5架构设计/阶段项目-实时协作Todo/`。<br>**核心**：共享清单 = 多对多，`list_members` 用 `(list_id, user_id)` 联合主键天然防重复；`todos` 同时有 `list_id`（属于哪张清单）和 `created_by`（谁加的），与 `todo_lists.owner_id` 三者分工；<br>`due_at` 用 `DateTime(timezone=True)`，`reminded` 标记提醒已发防重复推送；<br>relationship 三向镜像（User.owned_lists ↔ TodoList.owner、TodoList.members ↔ ListMember.list、TodoList.todos ↔ Todo.list、ListMember.user ↔ User.memberships）+ `cascade="all, delete-orphan"`。<br>**设计选择 A**：owner 也写入 `list_members`，权限判断统一为「成员行是否存在」，`owner_id` 只用于管理员操作。<br>**探底**：Q2 HTTP→WS 推送链路答对、Q3 跨进程用 Redis Pub/Sub 答对；但看不懂表关系图，用具体数据行 + `list_id`/`created_by` 例子讲透。<br>**踩坑**：`ForeignKey("user.id")` 单复数（表名 users，不是类名 User），导致两条测试连锁失败。<br>用户主动要求逐个解释四个模型（含 owned_lists 是 TodoList、memberships 是 ListMember 的形状差异）。<br>Alembic autogenerate → upgrade → psql 验证四表 + 联合主键 + FK + `joined_at DEFAULT now()`，check_task1.py 全绿。 |
| 2026-12-01 | 26 WebSockets ✅ 完成 | 6 练习 18 项断言全绿 + Review。<br>**环境**：FastAPI 0.141 / starlette 1.6 / TestClient.websocket_connect。<br>**核心**：WS 起点是带 `Upgrade: websocket` 的 HTTP 请求，`101 Switching Protocols` 后 TCP 连接被征用为全双工帧通道（keep-alive 也解决不了"服务器主动推"）；<br>FastAPI 端点 accept 必须先、函数体=连接一生、`while True` 常态、`WebSocketDisconnect` 是正常退出；**函数 return → 前端 onclose(1000)** 不是 onerror（用户猜错）；<br>ConnectionManager 的 active 存**连接对象本身**（用户先答"客户端 id"）、broadcast 遍历 `list()` 拷贝；房间 dict[str, list] + `setdefault` 取或建；**`get(room, []).append` 只读不写、静默失效**（用户不知道）；<br>浏览器 WS API 不能带 Authorization 头 → query token / cookie / 首消息，先 accept 再 `close(1008)` 客户端才拿得到关闭码；HTTP POST 与 WS 端点共享进程内 manager；<br>多 worker 时内存表互不可见（用户答"不知道 B 能不能收到"）→ Redis Pub/Sub，用户能完整复述路径；sticky session 不解决跨进程广播。<br>**踩坑**：练习2 JS 迁移四连（`push` / `accept()` 未 await 且存 None / `pop(值)` / `send_text` 缺 await）；<br>练习3 同名对象拿错（类内用模块级 `rooms` 实例、`self.disconnect(self, ws)`、`rooms.remove(room)`）+ 房间覆盖赋值 + get/setdefault 分不清；问"leave 看不懂"→ 用 red 房间 A/B 逐行走；<br>练习4、练习5 后半、练习6 用户说不会写 → Claude 补写并讲解（建议遮住练习6默写）。<br>**Claude 的锅**：未实现端点不 accept 导致 TestClient 挂死 120s，已给每个测试加 `signal.alarm(5)` 超时。<br>**笔记**见 `5架构设计/26WebSockets/notes.md`。 |
| 2026-12-09 | 27 structlog ✅ 完成 · 第六阶段开篇 | 6 练习全绿 + FastAPI 集成 `check.py` **26 项断言全绿**。<br>**环境**：`structlog 26.1.0`（装进项目 `.venv`）。<br>**核心**：日志 = 带级别/时间戳/结构化字段的事件，`print` 只是文本；`bind` **返回新 logger**（不可变链，父级不被污染）；`**fields` 打包/拆包对称（定义收、调用拆）；<br>`configure` 两件事——processors 链（dict 依次变形，Renderer 最后变字符串）与 wrapper_class（`make_filtering_bound_logger` 把低于级别的方法换成**直接 return None**，不是打完再过滤）；<br>processor 签名 `(logger, method_name, event_dict)`，返回 dict/str/`DropEvent`；`redact` 脱敏用推导式**新建** dict 不改入参；<br>`bound_contextvars` 靠 contextvars 在**打日志那一刻**查当前上下文，退出 with 自动清理，前提是链里有 `merge_contextvars`；<br>`log.exception` 必须在 except 内调用，要 `format_exc_info` 才把 traceback 变成 `exception` 字段；`ConsoleRenderer` 开发 / `JSONRenderer` 生产；<br>**集成**：中间件 `clear → bind_contextvars(request_id, method, path) → try/except/else/finally`，成功打 request_finished + 回显 `X-Request-ID`，异常打 request_failed + traceback，finally 清上下文，请求之间互不串。<br>**探底 Q1/Q2 全「不知道」、bind 题「不清楚」、空转检查题「不知道」→ 均直接讲解**。<br>**练习 1** 三轮才过（get_logger 新建忽略 base → `bind(base)` 位置参数 TypeError → `for key,val in fields` 解包失败 → 返回值丢失），根因是没建立「复制+返回」与 `**` 拆包模型，最后 Claude 写出 `base.bind(**fields)` 讲透；<br>**练习 2** 用户要求 Claude 写后说「看不懂」→ 拆四块积木分别实跑（StringIO+redirect、getattr 级别数字、configure 过滤、reset_defaults）；练习 3–6 用户要求 Claude 写并逐行讲。<br>**Claude 自己的错**：说「logger 必须在 with 内创建」不准确——get_logger/bind 是懒代理，第一次打日志才创建 PrintLogger，且 `file is stdout` 时渲染取当前 sys.stdout，只要打日志动作在 with 内即可，已向用户更正。<br>**踩坑**：`bind(fields)` 位置参数、dict 遍历只得 key、bind 返回值丢弃、processor 不能直接塞 `list.append`、JSONRenderer 要先实例化、无 merge_contextvars 字段不出现、无 format_exc_info 看不到 traceback、测试间不 reset_defaults 全局配置污染。<br>**笔记**见 `6生产就绪/27structlog/notes.md`。 |
| 2026-12-11 | 28 Prometheus + Grafana ✅ 完成 | **练习 1**–7 全绿（18 项断言）+ **真实 Prometheus/Grafana 栈 check.py 10 项全绿**。<br>**核心**：监控四大黄金信号（Latency/Traffic/Errors/Saturation）；日志=明细小票、指标=汇总账本（贵/慢/存不久）；<br>Counter 只增、Gauge 可增可减、Histogram 累计桶、Summary 客户端分位；判据「会不会下降」；<br>exposition 三要素（名字+labels+值），`le` 是 ≤ 且桶累计，`+Inf` = `_count`；rate=增长量/秒且 `curr<prev` 视为重启；P95=第一个累计 ≥95% 的桶（真实实现桶内插值）；<br>Prometheus 是 **pull**，`up` 自动生成（1 活 / 0 抓不到）；PromQL `sum by (path) rate()`、5xx 占比、`histogram_quantile(0.95, sum by (le) ...)`；Grafana=可视化外壳（数据源/面板/仪表盘/告警）。<br>**探底 Q1/Q2 全不知道 → 直接讲**；<br>**概念错题**：活跃 WS 连接数答 Counter（应为 Gauge，没意识到会断开下降）；「日志为何不能当指标」答不出；<br>**练习 1**/2/7 用户明确要求 Claude 写并逐行讲；练习 3/5/6 一次做对；练习 4 拼写 `startswidth` + 行尾空格；<br>**主动提问** HELP 行、`registry=registry`、空行/# 注释跳过写法；检查题 up=0 vs Counter 不涨答对。<br>**环境**：WSL 无 pip/ensurepip/Docker → 装 uv + `.venv`（Python 3.10），下载 Prometheus 3.16.0 + Grafana 11.5.2 独立二进制到 `~/.local/opt/monitoring/`；app.py / load.py / prometheus.yml / grafana provisioning / start_demo.sh / stop_demo.sh；<br>现场演示 kill 服务 up 1→0→1。<br>**Claude 的锅**：测试块多调一次 /hello（计数错）、load.py 只捕获 URLError 被 ConnectionResetError 崩掉（改 OSError）、旧 uvicorn 子进程占端口。<br>**笔记**见 `6生产就绪/28PrometheusGrafana/notes.md`。 |
| 2026-12-17 | 29 Circuit Breaker ✅ 完成 | 8 道练习、**35/35 项测试通过**。<br>由 Todo 等待下游理解级联故障，区分重试次数和尝试次数、固定退避和随机上限。<br>修正清零后仍自增、open 到期不放行、试探失败漏切回 open、实例方法调用缺 now 等问题。<br>综合练习中理解 except 内 return 会结束函数，拒绝不记结果，放行后只记录一次最终结果。同步模拟下游与时钟。<br>提问、逐次纠错和复测时间线见[学习笔记](6生产就绪/29CircuitBreaker/notes.md)。 |
| 2026-12-19 | 30 Rate Limiting ✅ 完成 | 6 道练习、**27/27 项测试通过**。<br>纠正固定窗口 TTL 写死、放行分支漏 return、Lua 范围边界与 ZADD 参数顺序。<br>用 ZSet 记录唯一请求，放行后刷新 TTL。20 个并发请求争最后 1 个名额，仅放行 1 个。<br>slowapi 按用户 ID 与 HTTP 方法计数。练习 6 两个应用共享额度，A → B → A 返回 200、200、429。<br>讨论 Pub/Sub 漏消息，四进程实测共享 Redis 将放行数从 400 降至 100。<br>[学习笔记与纠错记录](6生产就绪/30RateLimiting/notes.md) |
| 2026-12-20 | 31 Kubernetes · 练习 1–2 ✅ | 从 Todo API 多副本理解调谐。正确推演 3 → 5 → 2 的扩缩容，独立实现 plan_replicas，**6/6 项测试通过**，涵盖从零扩容、缩容到零和零副本保持不变。<br>练习 2 最初遍历 `pod.spec`，漏取 containers 且用点号访问字典。<br>补上 containers、改用 `item.get("name")` 后仍在 `pod.spec` 报 `AttributeError`，最终改用 `pod["spec"]["containers"]` 按顺序读取容器，**3/3 项测试通过**。 |
| 2026-12-20 | 31 Kubernetes · 练习 3 ✅ | Service 标签匹配 **7/7 项通过**。<br>直接遍历 selector 时尝试解包字符串键导致 `ValueError`，改用 `selector.items()` 按 key、val 顺序取值。<br>用 `labels.get(key)` 处理缺失标签，遇到不匹配立即返回 False，全部匹配才返回 True。 |
| 2026-12-20 | 31 Kubernetes · 练习 4 ✅ | 能定位 todo 与 todo-api 标签不匹配。<br>初次把显式访问端口 8080 写成 80，复练正确区分 **Service 入口 9000 和 FastAPI 监听端口 8000**。<br>独立完成 service.yaml，selector、port、targetPort 三项本地检查通过，尚未在集群中验证。 |
| 2026-12-20 | 31 Kubernetes · 练习 5 ✅ | 起初把 Deployment 的 matchLabels 当成 Service 的选择器。<br>通过 kind 区分两份配置，理解两个选择器独立匹配 Pod 标签，额外的 env 标签不影响匹配。<br>独立完成 deployment.yaml，**7/7 项本地检查通过**。<br>尚未部署，检查时 Docker daemon 无法连接，kubectl 未列出任何 context。 |
| 2026-12-20 | 31 Kubernetes · 部署准备 | 理解 kubectl 是客户端、节点失联后的副本补建。讨论一个容器运行多个应用与多 Worker 的区别。<br>正确推算 3 个副本 × 4 个 Worker 各自限流 100 次会合计放行 1200 次，提出**用 Redis 共享额度**。 |
| 2026-12-20 | 31 Kubernetes · 构建镜像 | 回顾 `docker build -t todo-api:v1 .`，能说明 Dockerfile → 镜像 → 容器的关系。<br>在 app/ 中构建只读 FastAPI 示例，实测同一镜像启动的两个容器返回**相同的版本和不同的 hostname**。<br>已清理临时容器，尚未部署到 K8s。 |
| 2026-12-20 | 31 Kubernetes · 集群实战 | 理解同一台 Mac 上的 Kind 节点共享宿主机故障风险。<br>用章节目录下的 runtime/kind v0.30.0 创建 todo31 单节点集群，kubectl context 为 kind-todo31。导入 docker.io/library/todo-api:v1 并应用两份 YAML。<br>部署完成后首个请求连接被拒，检查日志确认三个 Uvicorn 均已监听 8000，随后通过集群内 http://todo-service:9000/todos **连续访问 18 次全部成功**，三个 Pod 各响应 6 次。<br>尚未配置 `readinessProbe`，首次失败原因未单独验证。 |
| 2026-12-20 | 31 Kubernetes · Pod 自愈 ✅ | 手动删除 8gxr9（10.244.0.6），用 `kubectl get pods -o wide -w` 观察旧 Pod 仍在 Terminating 时新 Pod ds962 已进入 Pending，随后被调度、创建容器，AGE 1s 时显示 Running。<br>复查 **Deployment 恢复 3/3**，EndpointSlice 已移除旧 IP 并纳入 10.244.0.8，新 Pod 收到 12 次 Service 请求中的 4 次。 |
| 2026-12-20 | 31 Kubernetes · 扩容 ✅ | 用 kubectl scale 从 3 扩到 5，新增 fdssl 和 w6r92。起初认为本地文件也会更新。<br>实查集群期望 5、就绪 5，**本地 deployment.yaml 仍为 3**。服务端预演重新 apply 会将期望改回 3，预演后集群仍为 5/5。 |
| 2026-12-20 | 31 Kubernetes · 缩容 ✅ | 重新执行 `kubectl apply -f deployment.yaml`，询问 configured 是否正常。<br>它表示已有资源的配置已更新，缩容结果需另行查验。<br>实查**期望、就绪、可用副本数均为 3**，fdssl 和 w6r92 已移除。 |
| 2026-12-20 | 31 Kubernetes · 探针 | 起初认为 `readinessProbe` 失败会重启容器，随后正确选择 **`livenessProbe` 处理应用死锁**。<br>实测 v1 的 /health 返回 404，/todos 返回 200。练习 6 使用无外部依赖的只读示例接口。 |
| 2026-12-20 | 31 Kubernetes · 练习 6 ✅ | 在容器下配置两个 HTTP 探针，访问 8000 端口的 /todos，检查间隔分别为 5 秒和 10 秒，失败阈值均为 3。<br>**8/8 项探针测试通过**，`kubectl apply --dry-run=server --validate=strict` 预检成功，尚未应用。 |
| 2026-12-20 | 31 Kubernetes · 滚动更新 ✅ | 应用探针配置后观察到先创建新 Pod。镜像仍为 todo-api:v1，**模板变化触发新 ReplicaSet** 685494dc75 从 0 扩到 3，旧 ReplicaSet 7ff697df47 从 3 缩到 0。<br>首个新 Pod tvxvp 的创建、容器启动、就绪分别发生在 19:54:35、36、37，最终 3/3 就绪。 |
| 2026-12-20 | 31 Kubernetes ✅ 完成 | 6 道练习，**34 项本地测试通过**。<br>正确判断首个新 Pod 未就绪时保留 3 个健康旧副本。<br>独立命名空间中仅将新模板的 readiness 路径改成 /health，实测返回 404，新 Pod 为 Running 0/1，旧副本处理全部 12 次请求。临时命名空间已清理。<br>[学习笔记与纠错记录](6生产就绪/31Kubernetes/notes.md) |
| 2026-12-20 | 32 System Design 🔄 开始 | 以短链接系统为第一个案例，准备讨论请求流程和多 Pod 共享数据。 |
| 2026-12-20 | 32 System Design · 短链接设计 | 初次列出创建和删除接口，随后补出 GET 查询。<br>讨论返回 JSON 与 HTTP 重定向的区别，以及 301 缓存如何影响改址和计数。选用 302 配合 no-store。<br>识别读写比 100∶1，提出用 Redis 缓存。通过两个并发写请求理解更新缓存可能乱序，改为**数据库提交后删除缓存**，能解释重复删除的幂等性。 |
| 2026-12-20 | 32 System Design · 练习 1 ✅ | 独立实现 estimate_qps，用 / 保留小数，**4/4 项测试通过**。<br>实测每天创建 100 万次、跳转 1 亿次，对应平均 11.57 和 1157.41 QPS。 |
| 2026-12-20 | 32 System Design · 缓存与限流 | 起初把 Redis 命中量当作查询量。<br>峰值每秒 11574 次跳转都查 Redis，**99% 命中时约 116 次查库**。<br>正确推算 Redis 宕机后每秒有 11574 次查询需要回源，指出共享同一 Redis 的限流器也会失效。<br>讨论熔断与本地限流，算出 12 个 Worker 各分 125 QPS，指出扩容后需重算。按最多 40 个 Worker 静态分配，每个 37 QPS，只有 12 个时合计 444 QPS，数据库预算会闲置。 |
| 2026-12-20 | 32 System Design · 短码生成 | 最初把字符数算成 56 并写反底数和指数，纠正为 62⁶。<br>提出插入前查重，能指出**并发冲突要用 UNIQUE 约束**。<br>讨论随机码重试成本后，主动提问怎样把自增 ID 转成 6 位短码。<br>手算 72 时把余数 10 直接拼成两位，得到 000101。按字符表把 10 映射为 a，得到 00001a。<br>复练 100 时正确把 38 映射为 C，得到 00001C。 |
| 2026-12-20 | 32 System Design · 练习 2 ✅ | 用户写出 divmod 循环收集余数，要求协助完成编码。Codex 补上逆序遍历、查字符表和 `zfill(6)`。<br>以 100 为例，依次得到余数 38、1，倒序查表得到 1C，再补零得到 00001C。<br>**9/9 项测试通过**。 |
| 2026-12-20 | 32 System Design · 短码选型与表设计 | 指出自增 ID 可预测，结合产品需求选择**随机短码**。<br>提出保留过期时间、统计和软删除字段，明确 stat 表示点击次数，改用 click_count。选对 short_code 唯一约束，发现每次跳转直接更新计数会造成高频写入。 |
| 2026-12-20 | 32 System Design · 点击计数与幂等 | 回顾 Redis INCR。先提出读后立即删除，再提出临时 key。<br>讨论 GETDEL 后宕机丢失增量，改用 RENAMENX 原子转移到带批次 ID 的待处理 key。正确判断提交后、删 key 前宕机会导致重试多加 10000，主动追问如何实现幂等。<br>理解**批次记录与计数更新必须绑定**，重试复用原批次 ID，依靠主键去重。只有确认更新到目标行并一起提交，批次记录才代表已计入。 |
| 2026-12-20 | 32 System Design · 分布式锁 | 知道无 TTL 时宕机会阻塞后续抢锁，提出按 UUID 校验持有者、定时刷新 TTL。<br>曾回答用 GETDEL 释放锁，复习 Lua 原子比较并删除。<br>起初认为加锁后能移除批次表，通过提交后宕机的例子**区分互斥与幂等**。<br>忘记 Redis 客户端用法，回顾第 16 章 redis.Redis。项目 .venv 已连通本机 Redis 15 号库。<br>练习 3 新增 8 项测试，三个函数待实现。 |
| 2026-12-20 | 32 System Design · 练习 3 抢锁与释放 | 正确判断两个客户端先后抢锁返回 True、False。<br>acquire_lock 通过 2 项测试。<br>按用户要求由 Codex 实现 release_lock，**Lua 原子校验 token 后删除**。eval 的 1 表示一个键，key 对应 `KEYS[1]`，token 对应 `ARGV[1]`。<br>真实 Redis 验证持有者释放、旧持有者无法误删新锁、锁不存在三项通过。续期尚未实现。 |
| 2026-12-20 | 32 System Design · 练习 3 续期初测 | eval 参数位置正确。锁不存在时通过。<br>第 83 行 token 相等就返回 0，导致 **A 自己续期失败**。B 接手后 A 反而进入第 86 行 SET，把 B 的 token 覆盖为字符串 60，TTL 变成 -1。<br>待调整判断方向并改用 EXPIRE 后复测。 |
| 2026-12-20 | 32 System Design · 练习 3 续期复测 | 已修正判断方向，改用 EXPIRE 更新 TTL。<br>第 83 行误用 Python 的 `!=`，Lua 编译报错，3 项续期测试均未执行到业务逻辑。<br>仅在内存中替换为 `~=` 后，真实 Redis 复测共 **21/21 项通过**。练习文件待本人修改。 |
| 2026-12-20 | 32 System Design · 练习 3 ✅ | 改用 Lua 不等号时输入了全角 ～，编译仍失败。<br>Codex 仅将全角 ～ 改成半角 ~，保留其余逻辑。<br>续期 **3/3 项通过**，验证持有者可续期、旧持有者不能改新锁、锁不存在时返回 False。<br>Review 发现 token 不匹配的判断已涵盖锁不存在的情况，可省去第二次 GET。 |
| 2026-12-20 | 32 System Design · 短链接架构图 | [系统架构与请求路径](6生产就绪/32SystemDesign/architecture.md)串联创建与修改、302 跳转、异步点击统计和 Redis 故障降级。<br>正常请求使用缓存及增量计数，按分钟批量写库。 |
| 2026-12-21 | 32 System Design · 短链接案例 ✅ | 用户确认已理解架构图中的各条业务路径。<br>下一案例为 Twitter 关注信息流。 |
| 2026-12-21 | 32 System Design · 关注关系与 JOIN | 提出 users、follows、tweets 三张表和倒序查询。<br>起初以为 JOIN 中的等号只能匹配一个作者。<br>用 JS flatMap 和 filter 拆解后，正确算出三位作者各发 10、20、0 条时会匹配 30 行。 |
| 2026-12-21 | 32 System Design · 推拉结合 | 读多写少时选择**预先分发**。<br>对大 V 是否也要推送有疑问，讨论普通作者异步推入粉丝收件箱、大 V 只更新作者时间线、读时合并。<br>提出发帖和分发任务放入事务，进一步讨论同库写入推文与 outbox，再由后台投递消息。 |
| 2026-12-21 | 32 System Design · 练习 4 🔄 | 识别重复消费需要幂等，选对 ZSet 和原始发布时间分数。<br>练习 1–3 复测 **21/21 通过**。练习 4 已准备首次投递、旧推文晚到、旧消息重试、同时发布两条共 4 项测试，待本人实现。 |
| 2026-12-21 | 32 System Design · 练习 4 ✅ | 起初不熟悉 zadd 的写法，看过排行榜示例后自行完成 `client.zadd(key, {tweet_id: published_at})`，**4/4 项通过**。<br>追问 zadd 是什么 API。查看本地 redis-py 源码，确认客户端将字典转换成 Redis 命令 `ZADD key score member`。<br>实测同一成员依次写入 100、100、200，返回 1、0、0，最后分数为 200。<br>默认返回新增成员数，**重试应沿用原始发布时间**。 |
| 2026-12-23 | 32 System Design · K 路归并 🔄 | 提出发布时间可能相同，明确不同推文要保留。正确判断取最新 20 条时每路最多取 20 条，每次从弹出的来源补充，越界就停止补充该路。<br>起初只想到保存来源，讨论了如何用下标定位下一条。<br>首次接触优先队列和 heapq，学习用负时间戳优先取最新推文。同一时间按来源下标、元素下标比较，堆不会去重。<br>练习 5 待实现。 |
| 2026-12-23 | 32 System Design · 练习 5 初测 | `for x, index in sources` 会把每个来源里的推文拆给两个变量，来源长度不等于 2 时出现 `ValueError`。<br>用 enumerate 获取来源下标和列表，跳过空列表。<br>堆元素应保存**负时间戳、来源下标、推文下标**。heappop 返回整个元组，须用两个下标回到原列表取 ID。<br>待本人修改并复测。 |
| 2026-12-23 | 32 System Design · 练习 5 复测 | 初始化和越界判断正确。<br>三路合并重复返回 I，另两项报 `IndexError`。<br>补入时读取 sources[i]，却将初始化循环结束后保留的 index 写入堆，导致下次从错误来源取推文。<br>仅在内存中将第 129 行的 index 换成 i 后，练习 1–5 共 **32/32 项通过**。练习文件待本人修改。 |
| 2026-12-23 | 32 System Design · 练习 5 ✅ | 本人将补入堆时的来源下标改为本轮弹出的 i，只推进该来源的推文下标 j。<br>直接运行已保存的 practice.py，练习 5 **全部 7 项通过**，含同时间发布、空来源、一路耗尽等场景。<br>Review 建议将 i、j 命名为 source_idx、tweet_idx，便于辨认两个下标。 |
| 2026-12-23 | 32 System Design · 复合游标 | 正确识别只按时间翻页会漏掉同一时刻的推文。<br>**按发布时间和整数 ID 双降序**，下一页用 `(published_at, tweet_id) < (上页时间, 上页 ID)`。<br>起初想去掉堆中的来源下标，讨论排序和定位的分工。曾误判 -101 比 -105 先出最小堆，复习负数比较后正确判断不同时间的出堆顺序。 |
| 2026-12-23 | 32 System Design · 批量查询与分页 | 回顾 N+1，提出用 IN 批量查正文。IN 不保证返回顺序，用 ID 映射按候选顺序组装。<br>选择跳过已删除的推文，允许一页不足额。理解**游标跟随本页最后扫描的候选**，即使它已删除。<br>学习多取一条判断 has_more，正确指出第 20 条作为游标，第 21 条留给下一页。练习 6 使用已排序候选和模拟数据库结果。 |
| 2026-12-23 | 32 System Design · 练习 6 切片 | 已正确判断 has_more。<br>调用 JavaScript 的 `candidates.slice(0, -1)` 触发 `AttributeError`。用两条候选、每页两条复现了直接去尾会漏掉末条的问题。<br>Python 用 `candidates[:page_size]` 取本页，有下一页时用 `page[-1]` 取完整游标。待本人修改。 |
| 2026-12-23 | 32 System Design · 练习 6 ✅ | 本人已修正切片，写好游标和 `dict(rows)`，并正确识别候选中的发布时间与推文 ID。<br>按本人要求由 Codex 补齐遍历、跳过已删除的推文和返回结果。<br>先按候选确定游标，再按 ID 查正文，保证页尾或整页被删时仍能翻页。**7/7 项通过**。 |
| 2026-12-23 | 32 System Design · 多来源分页 | 追问首批候选用完后如何继续。<br>理解**每页用同一复合游标重新查各来源**，本次未消费的候选无需单独缓存。每路最多取 N+1 条，全局归并也最多取 N+1 条，根据归并后的候选数量判断 has_more。 |
| 2026-12-23 | 32 System Design · ZSet 字典序 | 理解 member 唯一、同分按字典序排列，提出将数字 ID 左侧补零。<br>识别出游标推文在其他来源可能不存在，无法用 zrevrank 定位。<br>用新测试集合将 score 统一为 0，member 编码为定宽时间和 ID。<br>实测 zrevrangebylex 的排他上界 (000500:000100 在游标成员存在和缺失时均取到同秒的 99 及更早的 98。 |
| 2026-12-23 | 32 System Design · 跨来源游标 | 追问复合字段在流程中的使用时机。<br>写入时用固定宽度的原始发布时间和 ID 组成 member，重试时保持两者不变。理解归并后用第 20 条候选生成游标，下一页每个来源用同一游标作排他上界，各取最多 21 条。<br>zrevrank 依赖成员存在，字典序范围查询只比较边界。 |
| 2026-12-24 | 32 System Design · Redis Pipeline | 忘记了 Pipeline 的作用。<br>用三个来源演示先在客户端排队，再在循环外调用 execute() 批量发送，减少逐条等待的网络开销。<br>实测第二个来源没有数据时，结果仍在对应位置保留空列表。 |
| 2026-12-24 | 32 System Design · 分批 Pipeline 与 Top K | 起初认为独立的命令会并行执行。讨论单个 Redis 实例依次处理普通查询，Pipeline 减少逐条等待。<br>指出一次取百万条响应太大，分批后如果持续 extend 仍会累积内存。<br>理解上一批的**前 21 条**会与下一批归并。第 22 条已有 21 条排在它前面，后续加入候选也不会让它进入前 21。 |
| 2026-12-24 | 32 System Design · 练习 7 🔄 | **7A** 用真实 Redis 测试来源顺序、空列表和排他边界。<br>**7B** 检查每批提交数量、同秒按 ID 倒序、保留额外一条以及不足整批等情况。两个函数留给本人实现。 |
| 2026-12-24 | 32 System Design · 练习 7A 初测 | 非事务 Pipeline 和循环外提交正确。<br>两项均返回 None，原因是未返回 execute() 的结果。<br>内存中补上 return 后，发现按排名取 0 到 20 忽略了 upper_bound 和 limit，翻页时再次取到游标。<br>改用 zrevrangebylex 指定排他上界和条数后，内存复测 **2/2 通过**。源码待本人修改。 |
| 2026-12-24 | 32 System Design · 练习 7A 复测 | 上界和条数已传对。<br>下界写成下划线 `_` 导致 Redis 报范围无效。<br>在内存中换成减号 `-` 后，两个测试都得到 None。<br>赋值给 result 只保存在函数内部，补上 `return result` 后 **2/2 通过**。源码待本人修改。 |
| 2026-12-24 | 32 System Design · 练习 7A ✅ | 本人将下界改为减号，循环结束后直接返回 `pipe.execute()`。<br>本机 Redis 复测 **2/2 通过**，确认每批只提交一次、空来源保留位置、翻页排除游标且同秒较小的 ID 仍能取到。<br>return 后的 pass 可以清理。 |
| 2026-12-24 | 32 System Design · 练习 7B 游标 | 首页分支把 k 设为 None，下一行无条件赋值又覆盖了它。<br>实际跟踪 page_size 为 20 时，首页和翻页最终均为 `k = 21`，upper_bound 均未定义。<br>**k 控制取多少条，cursor 决定从哪里开始取**。 |
| 2026-12-24 | 32 System Design · 练习 7B 游标格式 | 首页上界和元组解包正确。<br>翻页时整数调用 zfill 报 `AttributeError`，zfill(0) 也无法补齐六位，且缺少排他上界前缀。<br>内存中验证两个整数都用 :06d 格式化，并加左括号前缀后，(500, 100) 得到 `(000500:000100`。<br>复测时已把两个宽度都改为 6，首页通过。游标 (500, 100) 和 (9, 3) 仍因整数直接调用 zfill 报错，排他前缀也待补。 |
| 2026-12-24 | 32 System Design · zfill 与整数格式化 | 主动追问 zfill 的写法。<br>整数先转为字符串再调用 `str(n).zfill(6)`，6 表示**最小总长度**，超长不会截断。<br>已加排他前缀，格式写成 `:06D` 导致 `ValueError`。小写 `:06d` 与 zfill 在本题的两组游标上结果一致。 |
| 2026-12-24 | 32 System Design · 练习 7B 第一步 ✅ | 本人将两处格式改为小写 `:06d`。<br>实测 page_size 为 20 时三组 k 均为 21，首页上界为 `+`，(500, 100) 和 (9, 3) 分别生成 `(000500:000100` 和 `(000009:000003`。<br>分批查询和归并尚未实现。 |
| 2026-12-24 | 32 System Design · 练习 7B 分批调用 | 切片由逗号改为冒号后正确，但传入全部 keys 和 batch_size，且未接收返回值。<br>用 5 个来源、每批 2 个、每页 20 条实测，三次均查全部 5 个来源，每路只取 2 条。<br>内存中换成 batch_keys 和 k 后按 2、2、1 分批，每路最多取 21 条。待本人修改。 |
| 2026-12-24 | 32 System Design · 练习 7B 分批复测 | 已传入 batch_keys，5 个来源按 AB、CD、E 查询。<br>每个来源准备 25 条，实测用 batch_size 当 limit 每路只返回 2 条，内存中改用 k 后每路返回 21 条。<br>仍需接收结果并归并。 |
| 2026-12-24 | 32 System Design · 练习 7B 分批查询 ✅ | 本人已将 limit 改为 k 并接收 batch_results。<br>实测 5 个来源各有 25 条，按 2、2、1 分批，每路取到 21 条。<br>尚未归并和返回候选，7B 六项测试仍返回 None。 |
| 2026-12-24 | 32 System Design · 练习 7B 归并初测 | 正确使用 `*batch_results` 展开多个来源。<br>把 `heapq.merge` 写成 heapq.merged 导致 5 项 `AttributeError`，空来源时 result 未赋值。<br>内存中仅修正拼写后看到 top_k 始终为空，result 仅保留末批。<br>改为每轮截取 k 条写回 top_k 后，三批同秒推文的前两名依次为 101、98 → 103、101 → 103、102。<br>待本人修改并解析字符串。 |
| 2026-12-24 | 32 System Design · 练习 7B 归并复测 | 本人已使用 `heapq.merge` 和 islice，每批更新 top_k。无来源时正确返回空列表。<br>其余 5 项的值与顺序均正确，返回类型仍是字符串列表。<br>仅在内存中将最终结果转为 (发布时间, 推文 ID) 整数元组后，全部 47 项通过。待本人实现最后的转换。 |
| 2026-12-24 | 32 System Design · 练习 7B 返回类型 | split 和 int 已正确，实际返回 [[600, 103]]，期望 [(600, 103)]。<br>Python 中 list 和 tuple 即使元素相同也不相等。<br>仅在内存中将 append 的参数改为元组，**47/47 项通过**。待本人修改。 |
| 2026-12-24 | 32 System Design · 练习 7B ✅ | 本人将 append 的参数改为两个整数构成的元组，返回类型符合 list[tuple[int, int]]。<br>直接运行保存的 practice.py，7B 的 6 项及全章 47 项测试均通过。<br>Review 建议用 published_at, tweet_id 解包 split 结果，让字段含义一目了然。 |
| 2026-12-24 | 32 System Design · 可迭代对象解包 | 追问 split 返回 list 为何可以解包。<br>实测 `member.split(":")` 返回两个字符串组成的列表，解包赋值后两个变量仍是字符串。可类比 JS 数组解构。<br>随后显式调用 int 并用逗号构造整数元组。 |
| 2026-12-24 | 32 System Design · 解包复习与信息流架构 | 起初以为普通解包会像 JS 一样忽略额外元素，实际会抛出 `ValueError`。<br>星号变量接收剩余元素组成的列表，可为空。<br>追问能否同时写两个星号，同一层只能有一个，嵌套时每层可各用一个。<br>已整理发帖分发、分批读取和翻页的流程图。 |
| 2026-12-24 | 32 System Design · Twitter 关注信息流 ✅ | 已确认理解架构图中的发帖分发与首页读取流程。<br>短链接、信息流两个案例完成，下一案例为聊天系统。 |
| 2026-12-24 | 32 System Design · 跨 Pod 投递 | 追问 Channel 的作用，用 JS 事件名类比。<br>提出每个 Pod 订阅独立频道，能串起 Redis 查 B 的在线路由、向 Pod 2 发 Pub/Sub 消息、Pod 2 从本地找到 B 的 WebSocket 并发送的过程。 |
| 2026-12-24 | 32 System Design · 离线补收 | 从只保存离线消息、并行写库和投递，推导出**先提交 PG 再实时投递**。PG 回滚无法撤回已发消息。<br>客户端保存后回 ACK，断线重连按游标补收。能解释 ACK 丢失后会重复投递，客户端按消息 ID 去重并再次确认。 |
| 2026-12-25 | 32 System Design · 多端同步 | 追问手机收到 100、电脑只收到 80 是否合理。电脑休眠期间会漏收消息。<br>多端同步时**每个设备按会话维护送达游标**，同一用户的各设备共享会话已读游标。<br>能识别先读再写的并发覆盖问题，理解用 PG 的 GREATEST 防止游标回退。 |
| 2026-12-28 | 32 System Design · 累计 ACK | 讨论同一设备为何仍需检查消息连续性。即使 WebSocket 有序，82 也可能保存失败。<br>能判断补齐 82 后可确认至 83，若 84 已保存而 85 缺失则确认至 84。提出逐个检查下一序号，**遇到缺口就停止**。<br>练习 8 待本人实现，重点检查乱序时能否从旧游标开始判断。 |
| 2026-12-28 | 32 System Design · 练习 8 ✅ | 追问 Python 的 while 语法。<br>给出循环条件后，本人用 `cursor += 1` 逐步推进，在循环外返回游标。遇到缺口立即停下，乱序和重复投递均处理正确。<br>练习 8 的 6 项测试及**全章 53 项测试全部通过**。 |
| 2026-12-28 | 32 System Design · 多设备在线路由 | 提出用用户 ID 和设备 ID 区分连接。复习 Redis Hash 后能用 HDEL 清理单个设备。<br>追问电脑心跳为何会给手机续期。<br>本机 Redis 8.10.3 实测，两台设备初始 TTL 均为 2 秒，1 秒后仅电脑发心跳。<br>用 EXPIRE 续整个 Key 时两条记录都保留，用 **HEXPIRE 单独续 macbook 字段**时只有电脑保留。 |
| 2026-12-28 | 32 System Design · 重连与心跳 | 能写出 HEXPIRE 单独续期。<br>起初提出断开时比较 Pod ID，同 Pod 重连时仍可能误删。追问心跳能否恢复路由，HEXPIRE 无法重建已删除的字段。<br>已理解**每次连接需要独立的 connection_id**，旧连接的延迟心跳可能误续新连接。<br>讨论了事务与 Lua 原子校验，练习 9 的 5 项测试待本人实现后验证。 |
| 2026-12-28 | 32 System Design · 练习 9 参数 | 写到 HGET 条件时卡住。当前 Python 只定义脚本字符串，未调用 eval，5 项均返回 None。<br>单独在 Redis 验证，HGET 只传 Key 会报**参数数量错误**，加上设备字段后读到 pod:2:bbb。<br>按 key、device、expected_route、ttl 的顺序传参，先练习把字段和路由代入 Lua 条件。 |
| 2026-12-28 | 32 System Design · 练习 9 Lua 条件 | 已正确用 `ARGV[1]` 指定设备并与 `ARGV[2]` 比较。<br>直接执行脚本时 then 后的冒号导致编译错误，去掉冒号后提示缺 end。<br>在内存中补上 end 后，当前连接返回 1，旧连接返回 0，**TTL 未改变**。<br>文件待本人修改，Python 尚未执行脚本，5 项测试仍返回 None。 |
| 2026-12-28 | 32 System Design · 练习 9 HEXPIRE | 已修正 then 和 end。<br>直接执行 Lua 时，未加引号的 FIELDS 被当成不存在的全局变量。<br>仅在内存中改为 "FIELDS" 后，旧连接返回 0，两台设备 TTL 保持 120 秒。当前连接返回 1，**手机续到 300 秒，电脑仍为 120 秒**。<br>Python 尚未调用脚本，5 项测试仍返回 None。 |
| 2026-12-28 | 32 System Design · 练习 9 EVAL | 已给 FIELDS 加引号并用 bool 转换结果。<br>漏传 numkeys，Redis 把字符串键名当成整数解析，5 项均报 value is not an integer or out of range。<br>只在内存中把 1 插到 script 和 key 之间，**58/58 项通过**。文件待本人修改。 |
| 2026-12-28 | 32 System Design · 练习 9 ✅ | 本人补上 `numkeys = 1`。<br>直接运行保存的 practice.py，练习 9 的 5 项和全章 58 项测试全部通过。<br>Lua 将路由比对与字段续期放在同一脚本中，同 Pod 或跨 Pod 重连后，旧心跳都无法替新连接续期。 |
| 2026-12-29 | 32 System Design · Redis 事务与连接注册 | 追问 MULTI/EXEC 后，能区分 EXEC 前断连丢弃队列和 **EXEC 时单条命令报错不回滚**。<br>本机 Redis 8.10.3 实测，HSET 成功后 HEXPIRE 因秒数非法失败，字段仍存在且 HTTL 为 -1。<br>改用 HSETEX 同时写入设备路由和过期时间，HTTL 为 30 秒。 |
| 2026-12-29 | 32 System Design · 同 Pod 多设备 | 直接用 HSETEX 续期可能让旧心跳覆盖新路由。<br>**同 Pod 多设备只需发布一次**，Pod 内用用户、设备两层字典查找连接。<br>起初以为直接遍历字典会拿到值，追问与 `keys()` 的差别。两者都遍历键，`values()` 取连接，`items()` 同时取设备与连接。 |
| 2026-12-29 | 32 System Design · 并发发送 | 追问循环中的 await 等什么。**逐台等待 send_text 会串行**，三次各 2 秒共约 6 秒。<br>本人提出并发发送，能用 JS 展开语法解释 `gather(*tasks)`。<br>复习 `heapq.merge` 的 reverse=True 要求各路输入已降序。 |
| 2026-12-29 | 32 System Design · 练习 10 | 想到用顺序或标识关联设备与结果。复习 gather 的 `return_exceptions=True`、zip 和嵌套解包。<br>起初写 `result not None`，改为 `is not None` 后能指出 True 也满足条件，成功会被误判。<br>用 `isinstance(result, Exception)` 识别普通异常。练习 10 待实现。 |
| 2026-12-29 | 32 System Design · 练习 10 初测 | `devices.values()` 和 `*tasks` 正确。<br>调用 gather 后**未等待或取回结果**，出现 exception was never retrieved。函数没有 return，5 项均得到 None。<br>在内存中用 await 和 `return_exceptions=True` 验证，手机断开、电脑成功时得到 `[ConnectionError('断开'), True]`。<br>待本人补上结果收集与失败名单。 |
| 2026-12-29 | 32 System Design · 练习 10 复测 | 已加 await 和 results。<br>return_exceptions 的首字母 r 误放进列表推导式，导致 `SyntaxError`。<br>仅在内存中移回后，前 58 项通过，练习 10 的 5 组 results 均正确，**函数尚未返回失败名单**。 |
| 2026-12-29 | 32 System Design · 练习 10 字典解包 | 已修正 return_exceptions，isinstance 和返回列表正确。<br>**直接遍历 devices 得到设备名字符串**，`(device, ws)` 会尝试拆分字符串，4 项报 `ValueError`。之前的嵌套解包示例使用的是 `list(devices.items())`。<br>仅在内存中去掉内层解包后 63/63 通过，待本人修改。 |
| 2026-12-29 | 32 System Design · 练习 10 ✅ | 已理解此前示例中的同名变量是元组列表，本题接收的是字典。<br>本人改成 `for device, result in zip(devices, results)`，直接复测 63/63 通过。<br>额外模拟发送期间手机断开并从共享字典删除，**实际失败的是 iphone，函数返回了 macbook**。<br>下一步讨论如何保留发送时的设备顺序。 |
| 2026-12-29 | 32 System Design · 练习 10 并发复测 | 已指出**删除设备会破坏设备名与结果的位置对应关系**。<br>新增用例复现手机掉线却返回 macbook，原有 63 项通过。<br>仅在内存中给设备字典做浅拷贝后 64/64 通过，待本人修改。 |
| 2026-12-29 | 32 System Design · 练习 10 快照 ✅ | 本人创建协程列表后、await 前复制 devices，用 snapshot_devices 和 results 配对。<br>直接运行保存的文件，6 项投递测试及全章 64 项全部通过。<br>当前两步之间没有 await，同一事件循环内的其他协程不会在此处插入。<br>建议先复制，再用 `snapshot_devices.values()` 创建协程，让对应关系更清晰。 |
| 2026-12-29 | 32 System Design · 独立超时与异常继承 | 选择为每台设备独立设置超时，起初以为 `TimeoutError` 无法通过 `isinstance(result, Exception)`。<br>用 wait_for 触发真实超时，gather 收集到 `[None, TimeoutError()]`。<br>**`TimeoutError` 经 OSError 继承 Exception**，精确类型比较为 False，isinstance 为 True，正确筛出 ipad。 |
| 2026-12-29 | 32 System Design · 练习 10 超时初测 | 在列表推导式里 await wait_for 会逐台等待，成功值传给 gather 时报 `TypeError`，失败则在 gather 前抛出。<br>模拟手机卡住，3 秒后抛出 `TimeoutError`，电脑未开始发送。<br>仅在内存中去掉内层 await 并遍历快照后，**64/64 通过**，电脑立即发送，约 3 秒后只返回 iphone。 |
| 2026-12-29 | 32 System Design · 练习 10 独立超时 ✅ | 本人去掉内层 await，保留 await gather，保存的文件通过 64/64 项。<br>另测手机卡住，电脑在 1 毫秒内完成模拟发送，约 3 秒后手机发送被取消，返回 `['iphone']`。<br>当前复制字典与创建协程之间没有 await，建议两处都使用 snapshot_devices，让发送与配对的数据来源一致。 |
| 2026-12-30 | 32 System Design · 在线补收 | 追问漏掉 82 后何时补收。收到 83 时可发现缺口，最后一条遗漏时通过**应用层心跳比较 Cursor 和 latest_seq**。<br>100 万用户每 10 秒一次，平均每秒 10 万次。<br>提出用 Redis 缓存最新序号并设置 TTL，过期后回源 PG。 |
| 2026-12-30 | 32 System Design · 缓存问题 | 将大量用户访问同一失效 Key 误判为**雪崩**。<br>单个热点 Key 失效是**击穿**，大量 Key 同时失效可能引发**雪崩**。<br>追问**缓存穿透**，明确缓存空值能拦住重复请求，随机不同 ID 仍可能逐次访问数据库。 |
| 2026-12-30 | 32 System Design · 布隆过滤器 | 首次接触 Bloom Filter，起初把重叠位置加到 2。<br>普通位数组重复置 1，**查到 0 可排除已插入**，全部为 1 仅代表可能存在。<br>能说明清零共享位会误伤其他 ID，并正确算出计数布隆过滤器删除已插入 ID 后的计数。 |
| 2026-12-30 | 32 System Design · 群聊创建顺序 | 在能预先取得 ID 且过滤器否定会直接拦截请求的前提下，选择**先更新过滤器，再提交 PG**。<br>能解释多查一次空结果比拒绝真实群聊更容易接受。 |
| 2026-12-30 | 32 System Design · 空值缓存与回源 | 提出 PG 提交后删除空值缓存。<br>若早先查空的请求随后才写入 NOT_FOUND，仍会短暂误报。<br>讨论短 TTL、按群聊 ID 加锁、**获得锁后再次检查缓存**，以及随机抖动、指数退避和有上限的重试。 |
| 2026-12-30 | 32 System Design · 故障降级 | 区分查询超时和确认不存在。前者可返回 503，**不能写入 NOT_FOUND**。<br>Redis 故障时无条件回源会使 PG 过载，需要限制回源请求，避免级联故障。 |
| 2026-12-30 | 32 System Design · 多 Pod 限流 | 提出用 Kubernetes 的 Pod 数量分摊 4,000 QPS 预算。<br>若最多 50 个 Pod 同时回源、每请求查一次，固定每 Pod 80 QPS 可限制总量。<br>本人算出 20 个 Pod 时合计 1,600 QPS，**只能利用预算的 40%**。 |
| 2026-12-30 | 32 System Design · 聊天降级 | 区分维持 WebSocket 的心跳和可暂停的最新序号检查。<br>容量紧张时**优先保障消息持久化**，其次是补收。<br>Redis 宕机时提出由 Pod 轮询 PG，再用本地 WebSocket 投递。 |
| 2026-12-31 | 32 System Design · 批量补收 | 提出一条 SQL 查一批用户。5 万用户每 500 人一批，3 秒一轮，**平均约 33.3 次查询/秒**。<br>追问如何同时写多组条件，借助 JS 复习 AND 与 OR。<br>用 VALUES 构造游标表后，本人指出按 receiver_id 和 user_id 关联，并用 `seq > last_seq` 筛选。<br>该示例暂按每人一个会话、一台设备简化。 |
| 2026-12-31 | 32 System Design · 按设备补收 | 能补出 conversation_id 关联条件，理解 **device_id 用来定位接收设备**。<br>两台设备都落后时，同一条消息会对应两行，对每行广播会重复投递。<br>复习字典下标缺键会抛 KeyError，用两层 get 查连接，离线时 continue。 |
| 2026-12-31 | 32 System Design · 分组投递 | 复习用 (用户 ID, 设备 ID) 区分不同用户的同名设备。<br>起初把并发层次说反，现能算出三台设备分别发送 3、1、1 条消息，每条耗时 1 秒，总耗时约 3 秒。<br>**设备之间并发，同一设备内部按序发送**。练习 11A 先分组。 |
| 2026-12-31 | 32 System Design · 练习 11A 初测 | 已用元组作键并按需初始化列表。<br>沿用讲解中的三元组解包，但测试每行是五字段字典，**迭代产生五个键名**，4 项报 `ValueError`。空输入因缺少 return 得到 None。<br>还需保存整行而非只保存 seq。 |
| 2026-12-31 | 32 System Design · 练习 11A 解包复测 | 改成五个变量后不再报 `ValueError`。<br>跟踪手机和电脑两条消息，函数内部得到 `{('receiver_id', 'device_id'): ['seq', 'seq']}`，因为**遍历字典得到键名**。<br>缺少 return 导致 5 项实际均为 None。 |
| 2026-12-31 | 32 System Design · 练习 11A 返回值 | 追问如何像 JS 对象解构一样按名称取值。<br>已逐行用字段名取值，按用户和设备分组并追加完整的 row。<br>函数末尾**缺少 return**，5 项结果均为 None。<br>仅在内存中补上循环外的 `return groups` 后，全部 69 项通过。 |
| 2026-12-31 | 32 System Design · 练习 11A ✅ | 本人将 `return groups` 放在 for 循环外。<br>直接运行保存的 practice.py，11A 的 5 项及**全章 69 项测试全部通过**。<br>分组保留完整消息及原始顺序，不同用户的同名设备也能正确分开。 |
| 2026-12-31 | 32 System Design · 练习 11B | 能判断连接在发送 82 时断开，**应停止在该连接上发送 83、84**。重连后按累计 ACK 补收。<br>已准备单设备串行发送练习，包含首条和中途断开等 5 项测试。 |
| 2026-12-31 | 32 System Design · 练习 11B 初测 | 串行等待和循环外返回 True 正确。<br>传入 content 字符串导致模拟连接调用 copy 报错。<br>仅在内存中换成完整 row 后，成功返回 None，调用 result.isinstance 报错，连接断开则直接抛出 `ConnectionError`。<br>区分直接 await 和 gather(`return_exceptions=True`) 后，内存中改用 try/except 复测 **74/74 通过**。 |
| 2026-12-31 | 32 System Design · 练习 11B 功能 ✅ | 已传完整 row，直接运行保存的文件，**74/74 项通过**。<br>模拟第 82 条断开只尝试了 81、82，返回 False。<br>额外模拟 `TypeError` 和 asyncio.CancelledError，裸 except 会将两者都转为 False。<br>仅在内存中改为 `except ConnectionError` 后，断开行为不变，另外两种异常正常向上传播。 |
| 2026-12-31 | 32 System Design · 练习 11B Review ✅ | 本人改为 `except ConnectionError`，直接复测 **74/74 通过**。<br>另测连接断开返回 False，类型错误和取消信号正常向上传播。<br>11C 已准备空批次、离线跳过、同名设备、并发和断开隔离测试。 |
| 2026-12-31 | 32 System Design · 练习 11C 连接查找 | 已用 group_messages、嵌套解包和两次 get。<br>跟踪模拟数据时，A 的 iphone 正确分到 81、82 并找到连接，A 的离线电脑与离线用户 B 均得到 None。<br>**尚未发送和返回**，11C 的 5 项结果均为 None。 |
| 2026-12-31 | 32 System Design · 练习 11C 收集协程 | 追问 tasks 在哪里定义，已在循环外初始化字典。<br>实测只收集了在线手机的 81、82 和电脑的 90，各一个协程，离线用户和设备均跳过。<br>**尚未调度协程**，运行提示 coroutine was never awaited，5 项均返回 None。 |
| 2026-12-31 | 32 System Design · 练习 11C 展开字典 | 直接写 `*tasks` 会**展开字典键**，gather 收到设备元组，4 项报 `TypeError`，空批次返回 None。<br>仅在内存中改用 `*tasks.values()` 后，手机断开、电脑正常时 results 为 `[False, True]`。<br>仍需返回结果字典。 |
| 2026-12-31 | 32 System Design · 练习 11C 缩进 | 已用 `*tasks.values()` 和 `zip(tasks.keys(), results)`。<br>gather 到 return 仍在外层循环内，**第一台在线设备就提前返回**，空批次得到 None，手机等待电脑的用例超时。<br>仅在内存中将 353–357 行整体左移一级后，**79/79 项通过**。 |
| 2026-12-31 | 32 System Design · 练习 11C ✅ | 本人将 gather、结果配对和返回移到循环外。<br>直接运行保存的文件，11C 的 5 项和**全章 79 项全部通过**。<br>手机断开不影响电脑，空批次返回空字典。<br>Review 仅在内存中将末尾四行简化为 `return dict(zip(tasks.keys(), results))`，79 项仍全部通过。 |
| 2026-12-31 | 32 System Design · 练习 11C 简化复测 | 本人已保存 `return dict(zip(tasks.keys(), results))`，直接运行全部 79 项通过。<br>**gather 按传入顺序返回结果**，恰好与本次 tasks 字典的键顺序对应。 |
| 2026-12-31 | 32 System Design · 批量累计确认 | 起初认为发送成功即可推进送达游标，复习后能区分服务端发送完成与客户端确认保存。<br>提出攒一批再确认，发现每 5 分钟确认会使 3 秒轮询反复投递。<br>练习 12 采用**新增 50 条连续消息或等待 1 秒**的触发规则。已正确判断缺 86 时最多确认 85，补齐后可确认 92。 |
| 2026-12-31 | 32 System Design · 练习 12 ✅ | 本人复用 advance_ack，用 `cursor - last_ack` 计算新增连续消息数。<br>没有进展时返回 None，否则用 or 判断 50 条或 1000 毫秒两个阈值。<br>直接复测 7/7 项和全章 **86/86 项通过**。<br>未达阈值时 Python 隐式返回 None，建议显式写出，便于看清此分支的意图。 |
| 2026-12-31 | 32 System Design · 累计回执定时器 | 起初选择每条消息重置定时器。每 100ms 一条时，直到 4.9 秒才会凑满 50 条。<br>改为**首条待确认消息启动一次 `setTimeout`**，后续消息不重置。满 50 条提前发送时清除定时器。<br>追问 1100ms 再来消息和空闲期间的行为，已理解新批次重新计时，空闲时无需轮询。用户用“回执单”概括 ACK 的作用。 |
| 2026-12-31 | 32 System Design · ACK 重发 | 已理解重复消息要去重并重发累计回执，混合收到 98～102 时只确认 102。<br>已写 `count == 0 and not need_resend_ack`，但未声明参数，**只有 count 为 0 时才会求值右侧**并触发 `NameError`。<br>仅在内存中加上默认参数后 86/86 通过，另测重复消息 999ms 不发、1000ms 确认 100，混合新消息确认 102。 |
| 2026-12-31 | 32 System Design · ACK 重发复测 ✅ | 本人补上 `need_resend_ack: bool = False`，解释了前六项 count 非零时 and 跳过右侧的原因。<br>**原有 86 项和新增 5 项均通过**，覆盖 999ms 与 1000ms 边界、混合新旧消息、序号缺口和清除重发标记。 |
| 2026-12-31 | 32 System Design · 即时聊天复盘 | 已整理[总图](6生产就绪/32SystemDesign/chat-architecture.svg)和[完整复盘](6生产就绪/32SystemDesign/chat-architecture.md)，区分服务端提交、设备送达和用户已读。<br>本机 PostgreSQL 实测同一会话两台设备的批量补收，手机 81～95 共 15 条，电脑 91～95 共 5 条。<br>练习复测 **91/91 通过**。 |
| 2026-12-31 | 32 System Design ✅ · 主路线完成 | 本人确认理解一对一聊天系统架构与全流程。<br>短链接 21 项、关注信息流 26 项、即时聊天 44 项，共 91 项复测通过。<br>[第 32 章笔记](6生产就绪/32SystemDesign/notes.md) 已归档。<br>**主路线 32/32，Python 预科 6/6**。 |

---

## 🔄 进度更新规则

1. **开始学一项**：将 ⬜ 改为 🔄
2. **完成一项**：将 🔄 改为 ✅，填写完成日期
3. **阶段项目完成**：在阶段项目表中标记 ✅
4. **更新「当前状态」表**：每次会话结束前更新当前阶段、当前学习项、总进度
5. **写学习日志**：至少写一行，记录今天的收获
