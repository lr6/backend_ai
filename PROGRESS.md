# 📊 学习进度追踪

> **单一真相来源** — 所有学习进度记录在此。
> 每次学习会话结束后必须更新此文件。
> Claude 打开项目时首先读取此文件。

---

## 🟢 当前状态

| 项目 | 值 |
|------|-----|
| **当前阶段** | 第六阶段：生产就绪 |
| **当前学习项** | 32 System Design（⬜ 未开始） |
| **总进度** | 主路线 **31 / 32**（第一至第五阶段及其项目全部完成，第六阶段完成 27–31） |
| **预科进度** | 第零阶段 **6 / 6** ✅ |
| **已完成阶段** | 第零阶段 ✅、第一阶段 ✅、第二阶段 ✅、第三阶段 ✅、第四阶段 ✅、第五阶段 ✅ |
| **最近学习日期** | 2026-12-20 |
| **最近学习内容** | 31 Kubernetes ✅ 6 道练习、34/34 项测试通过。在 Kind 上验证 Pod 自愈、Service 后端更新、3 → 5 → 3 扩缩容和滚动更新。新副本未就绪时，旧副本继续服务。 |

> **进度口径**：32 项指 `FRONTEND_TO_FULLSTACK.md` 里编号 1–32 的主路线；第零阶段 0.1–0.6 是 Python 预科，不在编号内，单独计 6/6。已学主题合计 31 + 6 = 37 个。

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
| 19 | ✅ | **Nginx** — 反向代理、负载均衡、静态文件 | 2026-11-15 | uvicorn=服务器/FastAPI=app 同进程、正反向代理判断标准、五层配置结构、`proxy_pass` 尾斜杠剥前缀、`proxy_set_header` 三件套、upstream 轮询、location 优先级（=`>`^~`>正则>最长前缀）、`try_files` SPA 回退；踩坑：`serve` 拼写、块指令后多 `;`、`return` 裸字符串/缺分号、`/img` 缺 `^~` 被正则抢占 |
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
| 32 | ⬜ | **System Design** — 设计经典系统 | — | — |

> 第六阶段无独立项目，在实际项目中逐步引入这些能力。

---

## 📝 学习日志

<!-- 每次会话结束后，在此记录关键收获和遇到的问题 -->

| 日期 | 学习项 | 关键收获 / 问题 |
|------|--------|----------------|
| 2026-08-11 | 0.1 语法基础 | 6个练习全部通过；踩坑：f-string 忘加 f、for in 遍历了 range 而不是参数 |
| 2026-08-12 | 0.2 数据结构 | 7个练习全部通过；踩坑：range(n) 从 0 开始忘写起始值、range(1, n) 不包含 n |
| 2026-08-12 | 0.3 类型提示 | 7个练习全部通过；踩坑：浮点数精度问题，用 round() 保留两位小数；TypedDict vs 普通 dict 的区别 |
| 2026-08-12 | 0.4 虚拟环境 & 包管理 | 5个练习全部通过；踩坑：Git Bash 下 source activate 不生效，改用 .venv/Scripts/python.exe 直接调用；and/or 逻辑写反；'None'（字符串）vs None |
| 2026-08-13 | 0.5 异步基础 | 6个练习全部通过；踩坑：asyncio.run 在协程内报 RuntimeError 应改用 await；gather(arr) 要 * 展开；asyncio.sleep 单位是秒 |
| 2026-08-13 | 0.6 Pydantic | 7个练习全部通过；踩坑：ValidationError 要 try/except 捕获否则程序崩溃；validate_age 与 negative_price_raises 的 True/False 语义相反 |
| 2026-08-14 | 阶段项目 CLI Todo | 4 命令全通；踩坑：json.dump 参数顺序反、w 模式读空文件报错、f-string 硬编码"标题"、delete 漏 save 只改内存没持久化 |
| 2026-08-24 | 1 FastAPI 入门 | 4 练习全通；踩坑：Pydantic 字段写成了嵌套 class 导致 AttributeError，字段应直接写在类体里 |
| 2026-08-24 | 2 REST API 设计 | 4 练习全通；踩坑：in 方向搞反、return 写循环里、状态码塞 body（犯 2 次）、dict 用点访问、return 当 raise 用 |
| 2026-08-24 | 3 FastAPI 进阶 | 3 练习一次全通无踩坑；Depends=依赖注入、中间件=拦截器、lifespan=yield 分界线 |
| 2026-08-24 | 4 自动文档 | 4 练习全通；踩坑：参数缺逗号、title 拼成 titlle、模型没被路由引用不进文档 |
| 2026-08-24 | 阶段项目 FastAPI Todo API | 18 测试全通；踩坑：JS 思维混入（splice/enumerate/三元）、id 塞进请求体模型、路径参数缺 :int |
| 2026-08-24 | 5 PostgreSQL（SQL 基础） | 6 练习全通；踩坑：SQL 当 Python 代码写（没引号/没 conn.execute）、execuye/NSERT 拼写、return cur 忘 fetchall |
| 2026-08-24 | 5 PostgreSQL（表设计） | 6 练习全通；踩坑：INTERGE 拼写、INSERT 缺 RETURNING id、SELECT 缺 WHERE、fetchone()[0] vs fetchone()、sername/(username) 缺逗号 |
| 2026-08-25 | 5 PostgreSQL（JOIN） | 6 练习全通；踩坑：`==` 当 SQL 相等、ORDER BY ASC 语序、fetchall 直接 return 忘列表推导、username 反复拼错、GROUP BY 规则（u.id 没进分组键）|
| 2026-08-25 | 5 PostgreSQL（索引） | 6 练习全通，学习项 5 完成；踩坑：pg_index 拼错（应 pg_indexes）、CREATE 漏 INDEX、arr.join(',') 方向写反（JS 数组方法 vs Python 字符串方法）、fetchall 忘列表推导（第 3 次）|
| 2026-08-27 | 6 SQLAlchemy 2.0 | 7 练习全通，学习项 6 完成；踩坑：select 构造≠执行（Select no attr / 反复）、count 缺 select_from+scalar、session.get 误 execute、commit(user) 传参、scalars() 挂 select、top 缺 .all()、done 非空需 default、relationship 只写一端忘 import、改名 rela_ 违反契约 |
| 2026-08-28 | 7 Alembic（进行中）| 配置完成（alembic.ini URL + env.py target_metadata + models.py）；踩坑：Todo 漏 __tablename__（InvalidRequestError）、macOS venv 路径是 bin/ 不是 Scripts/、autogenerate 生成空迁移（数据库已有 create_all 建的表，差异驱动无差异）；中断点见 07Alembic/学习进度快照.md |
| 2026-08-30 | 7 Alembic | 7 练习全通，学习项 7 完成；新建练习库 alembic_practice_db（不动 todo_orm_db），从零走通完整迁移：autogenerate 生成 create_table → upgrade → psql 验证 + alembic current；改模型加 due_date（Mapped[date | None] → nullable=True，sa.Date() 由类型注解自动推断）→ 第二个迁移（down_revision 成链）；downgrade -1 回滚验证列消失再恢复；history/current 看历史。踩坑核心：空迁移=无差异，autogenerate 是差异驱动 |
| 2026-08-30 | 8 Transactions | 7 练习全通，学习项 8 完成；新建练习库 transaction_practice_db。核心概念：ACID、READ COMMITTED vs REPEATABLE READ 快照、FOR UPDATE 行锁（锁到事务结束）。踩坑：return 当 raise（第 2 次）、execcute/execcute 拼写（第 N 次）、SQL 字符串缺引号/表名拼错 account、字符串拼接缺空格、**中文输入法弯引号 ‘ ’ 导致 unterminated quoted string**、VALUES 里逗号被引号包住、conn_b 不 commit 读不到修改、自己连接读自己未提交的改动不是脏读（要用另一个连接）、FOR UPDATE 后立刻 commit 锁提前释放 |
| 2026-10-14 | 10 N+1 Problem | 6 练习全通 + 代码 Review，学习项 10 完成；新建练习库 n1_practice_db。核心概念：懒加载 lazy="select"（访问 .todos 那一刻才发 SQL）、N+1=1+N、selectinload 2条（IN 批量）/joinedload 1条（LEFT JOIN）、`.unique()` 按主键去重（JOIN 后 9 行→3 对象）、多对一用 joinedload 不用 unique、聚合 func.count+group_by 是第三条路（零对象构造）。**探底两题全错**：以为 user.todos 不发 SQL、以为 10 用户是 2 条（实为 11 条）。踩坑：`session.get(User)` 忘传主键（学习项 6 的 get 特例忘了，用户明说"不记得了"）、`kk = []` 装 dict（学习项 9 同款 shape 错）、不会列表推导式写 `[t.title for t in u.todos]`、漏 `.all()` **3 次**（练习3/练习5/学习项6 的 top）、练习5 一行三错（SyntaxError 元组缺括号 + AttributeError Todo 无 name + `t.user` 对象没取 .name）、只 print 不 return 导致"实际 None"、字典推导式 `{name: cnt for rows, cnt in rows}` 名字对不上 NameError、全角 `！` 命令跑不起来。Review 三点：`.all()` 习惯、`kk`→`result` 命名、长行拆「构造/执行」两步 |
| 2026-10-20 | 阶段项目 PostgreSQL Todo API（Task 1）| 续上 10-15 开的头（database.py 三个 TODO 全空）。本轮目标：engine / SessionLocal / get_db 写通，`python database.py` 测试全绿 |
| 2026-11-02 | 阶段项目 PostgreSQL Todo API（Task 1 复跑 + Task 2 + Task 3）| Task 1 复跑测试全绿（engine / SessionLocal / get_db + 连接归还）；Task 2 models.py 测试全绿。核心概念：`mapped_column` 管列、`relationship` 管属性，两者平级**不能嵌套**；`back_populates` 填**对面类里的属性名**（User.todos→"user"，Todo.user→"todos"）；`ForeignKey("users.id")` 填**表名.列名**（数据库世界），类名 User 是 Python 世界。踩坑：`mapped_column(relationship(...))` 套娃**连踩 2 次**（先 Todo 后 User，改了这边坏那边），最后直接给出正确代码；探底问 back_populates 时答"不知道"，提示 owner 例子才猜中；`ForeignKey` 里 users 为何不是 User 一度不理解。Task 3 Alembic：alembic init → alembic.ini 填 URL → env.py 里 `from database import Base` + `import models`（关键：不 import 模型 metadata 为空）+ `target_metadata = Base.metadata` → autogenerate 检测到 users/todos 两张表 → upgrade head → psql 验证 3 张表（含 alembic_version）。验证「差异驱动」：不改模型再 autogenerate 得到空迁移（此 test 迁移已删）。`Detected sequence ... assuming SERIAL and omitting` = PG 自增序列噪音，ONLY `Detected added ...` 才是有差异。Task 4 schemas + CRUD：三层模型（ORM/请求/响应）、`from_attributes`、`Depends(get_db)`、`add/commit/refresh`、`db.get`、`select + where + scalars`、`model_dump(exclude_unset=True)`、404/201/204。踩坑：`db.get(models.User, user_id)` 用了不存在的变量（被测试块全局 user_id 掩盖成 FK IntegrityError，应用 `payload.user_id`）、`db.refresh()` 忘传对象、列表查询无条件 where（`== None` 编译成 IS NULL → 空列表，应 `if x is not None`）、`if done:` 把 False 当没传、`Field()` 空壳/漏 min_length、`if user in None:` TypeError。测试全绿后做了代码 Review + 清理 TODO/行尾空格；uvicorn 启动 + curl 走通 10 步全流程（含 404/204/二次删除/exclude_unset 验证），数据已清理 |

| 2026-10-13 | 9 Normalization | 5 练习全通 + 代码 Review，学习项 9 完成（9/7 开了头，隔 5 周续上）。核心概念：1NF 原子、2NF 部分依赖（真子集，前提是复合主键）、3NF 传递依赖（A→B→C 且 B 非主键）、复合主键=唯一标识一行的最小列组合。**最大问题：嵌套结构「拿错层」栽了两次** —— 练习3 `for d in deps` 把 key 当决定列；练习1 `rows.items()` 把 list 当 dict，且同一行连卡 3 次（三次都只改变量名没改方法）。其他踩坑：`return d` 返回字符串非 list、`[list(key)]` 多套一层、`key=[]` 配 `.add()`、Review 三点（命名 key / 循环内 set(pk) / 该用 .items()）|
| 2026-11-04 | 11 JWT | 6 练习全通 + 代码 Review，学习项 11 完成。核心概念：Session 有状态 vs JWT 无状态、Header.Payload.Signature（payload 只是 Base64 明文）、HMAC 签名防篡改（安全押在密钥上）、exp 是时间点不是分钟数、Access(15min)/Refresh(30天) 双 token、httpOnly cookie（JS 读不到，浏览器自动带）、服务端 store 存 refresh 实现吊销。探底：token 存 cookie + axios 拦截器答对；Session vs JWT 不知道；改 payload 是否生效答错「会的」；服务器重启不掉线、logout 后旧 access 仍可用答对。踩坑：`exp` 传分钟数导致 1970 年过期、`algorithm` vs `algorithms`、`datetime.now(timezone)` 传类、`timedelta(day=)` 单数、`type` 写成 `"refresh_token"`、dict 重复 key `access_token` 静默覆盖、`payload.type` dict 点访问（第 2 次）、`return JWTError` 当 raise（第 2 次）、`create_refresh_token(uid, "refresh")` 把 role 传成字面量（测试未覆盖 role，用户主动质疑才发现）。Review：长行拆 payload、错误消息具体化、引号统一 |
| 2026-11-05 | 13 passlib + bcrypt | 6 练习全通 + Review，学习项 13 完成（用户要求先 13 后 12，因 12 登录要用密码验证）。探底两题全答「不知道」→ 直接讲。核心：哈希≠加密（指纹类比、单向）、彩虹表/离线爆破、盐随机唯一且不保密（防预计算、不防拖库）、cost=2^n 故意慢、哈希串 `$2b$12$22位盐+31位摘要`、verify 从哈希取盐重算、needs_update 支持 cost/算法迁移、依赖锁版本（passlib 1.7.4 与 bcrypt 5 不兼容 → 固定 bcrypt 4.0.1）。踩坑：练习3 `.slice()` JS 写法、`split("$")` 开头空串导致下标整体错位、dict 重复 `version` 静默覆盖、cost 未 int；练习6 `verify` 返回值丢失 → 错误密码返回 True（测试全绿掩盖，复现后修复）、裸 `except:`；接口的 `verify` 检查题全答对。Claude 自己的错误：测试期望值盐/摘要长度手写成 24/29（应为 22/31），已用真实数据修正。练习 5 手写解析→讲解后改用 `needs_update` |
| 2026-11-09 | 12 FastAPI OAuth2 | 5 练习全通 + Review，学习项 12 完成。探底：token 放哪答「payload」（混淆 token 内部结构与请求位置）、公共逻辑机制答「中间件」（方向对机制错）、为何不放 query 答「不知道」。核心：`Authorization: Bearer`、Bearer 协议、URL 是日志/Referer 泄露点、Depends 链 vs 中间件（中间件跑在路由匹配前 + 无法注入 user + 不参与 Swagger）、`OAuth2PasswordRequestForm` 收 form 不收 JSON（前端要 URLSearchParams）、响应 `access_token`+`token_type`、401 必带 `WWW-Authenticate: Bearer`、401 vs 403、三种失败统一提示、双向 type 校验（access 防 refresh 冒充、refresh 防 access 换取）、router 级依赖默认安全、`tokenUrl` 给 Swagger。踩坑：`db.get(username)` 用错 key（key 是 id）、漏密码校验、**dict 点访问 4 次**（`u.username`/`user.id`/`current_user.id`/`user["user_id"]`）、练习4 只做了路由级依赖 + 新建 APIRouter 未赋值 + `include_router(router, APIRouter)`、练习5 复制练习2 后 `body` 未取 `.refresh_token`、type 仍写 access、用 claim 判用户存在、`create_refresh_token` 当 access、漏传 role（测试全绿但 admin 会被降级）。环境：缺 `python-multipart` 报 RuntimeError，已安装。Review：提取 `auth_error()` 函数、去 else、`from None`、缩进/残留 TODO。附带讲了 Python dict `.` vs `[]` 与 JS Map/普通对象命名空间的区别 |
| 2026-11-11 | 14 CORS | 5 练习全通，学习项 14 完成。核心概念：同源策略=浏览器拦（请求照发响应照回，浏览器拦 JS 读）、Origin=协议+域名+端口、简单请求=传统表单能发的（GET/HEAD/POST+三种 content-type）→ 直接发、非简单请求（JSON/PUT/DELETE/Authorization）→ 先 OPTIONS 预检、allow_methods/allow_headers 默认只有 GET/空必须显式写、allow_credentials=True 时 allow_origins 不能 *（evil.com 可带 cookie 冒充）、allow_origin_regex 正则放行动态端口。探底两题答对（application/json 触发预检、credentials 危险点）。踩坑：练习1 三 bug——`method in ["get"]` 大小写敏感（"GET" 不命中）、`headers in [安全头]` 是"整个列表在不在"而非"每个元素"、`content_type or ...` 短路放行 json 且 None 被误拦；练习2 忘 `return app`（**忘记 return 第 N 次**，AttributeError NoneType）；练习5 参数名 `allow_origins` vs `allow_origin_regex` 搞混 + raw 字符串 `\\d` 双反斜杠（docstring 里 `\\` 渲染才成 `\`）。**主动提问**：「not in 后面一会 () 一会 {}」→ tuple vs set vs list 概念模糊，空 `{}` 是 dict 不是 set |
| 2026-11-11 | 15 HTTPS / SSL/TLS | 3 个练习全通，学习项 15 完成。核心：HTTPS 在 TLS 上承载 HTTP；TLS 提供机密性、完整性、服务器身份认证；证书关联域名和公钥，客户端检查主机名、有效期和 CA 信任链，并验证服务器持有对应私钥；握手协商连接密钥，后续用对称会话密钥保护应用数据；证书有效不代表业务可信；FastAPI 部署常由反向代理/负载均衡器终止 TLS。探底起初以为 HTTPS 只加密、证书用途和完整性校验不清楚；讲解后能区分证书/非对称密码学与会话密钥/对称加密，并判断过期证书和不受信任链应拒绝。练习坑：写 `!expired`（JS 写法）触发 Python SyntaxError，改为 `not`；先用单一复合条件，所有失败都落到 `hostname_mismatch`，后改成按验证优先级逐项提前返回；练习3握手列表一次写对。Review：嵌套条件改为 guard clauses，长列表拆行。补充准确性：练习握手顺序是概念模型，不是 TLS 1.3 精确消息序列；TLS 1.3 在 ClientHello/ServerHello 的 key_share 阶段已进行密钥协商，证书签名（CertificateVerify）与 Finished 用于认证和确认握手/密钥，之后才进入应用数据保护。 |
| 2026-11-11 | 阶段项目 · 认证 Todo API | 5 个 Task 全部完成，第三阶段收尾 ✅。新建 `auth_todo_db` + 项目目录。核心：User 加 `password_hash`（String(255) 为算法迁移留余量）；security.py 拆成密码/JWT 两组纯函数；TokenPair + RefreshRequest；`TodoCreate` 删掉 `user_id`（IDOR 防御，身份从 token 来）；`OAuth2PasswordBearer` + `get_current_user` 依赖链；单条操作 SQL 同时带 `id` 和 `user_id`，越权统一 404；PATCH 用 `exclude_unset` + `setattr` + commit（Unit of Work）。35 条 TestClient 测试全绿 + uvicorn/curl 端到端 8 步验证（伪造 user_id 被忽略、refresh 冒充 access 401、401 带 WWW-Authenticate）。探底答对「token 放请求头」「user_id 不让客户端传」。踩坑：`String(100)`、`arget_metadata`、`"refesh"`、`decode_token` 四连错（不查 type=安全漏洞 / `raise ("401")` 字符串 / `except JWTError` 把过期异常降级 / algorithms 传字符串）、`Field(1, max_length=120)` 把 default 当 min_length、注册路由 select 构造当执行 + 逻辑反 + `payload["password"]` + `db.add(dict)` + `db.refresh()` 缺参 + `uaername`、登录条件三次才对（`user is not None or verify` → 缺 `not`）、PATCH 没用 payload 导致 200 但没更新。主动提问：String(255) 为何不是 60、encode 的 algorithm 为何是字符串、函数怎么区分 token 无效/过期（答：异常类型）、raise 的文本能否改、`db.refresh(user)` 为何带参数、`not` 是否等于 JS `!`、为什么 `schemas.TokenPair(...)`、refresh token 为何带 user_id。笔记见 `3认证安全/阶段项目-认证TodoAPI/notes.md`。 |
| 2026-11-12 | 16 Redis 缓存（进行中）| 练习 1–5 完成，6–7 下次继续。环境：brew 装 Redis 8.10.3 + redis-py 8.1.0，`brew services start redis`，练习用 db=15。核心：缓存=空间换时间（Vue computed 类比，区别是后端要手动失效）、Cache-Aside 读路径（命中返回/未命中查库回填+TTL）、写时三策略（删缓存/更新缓存/只靠 TTL，为何是删）、**先更新 DB 再删缓存**（先删后写的翻车时间线、缓存回填竞争、延迟双删、最终一致）、Redis 只存字符串要 json.dumps/loads、缓存穿透与哨兵 `"__missing__"`（短 TTL 原因、先判哨兵再 loads）。踩坑：练习1 参数写死成摆设；练习3 **四轮**才改对（key 无 `todo:` 前缀、读一个 key 写另一个、f-string 拼成 `todotodo_id:`、查到仍 return None、`FAKE_DB[]` KeyError、回填的是标签字符串不是 JSON）；练习4 `KeyError: 999` + `delete(todo_id)` 删错 key + 冗余赋值；练习5 哨兵被 `json.dumps(None)` 覆盖成 `"null"`、命中分支漏 `return json.loads`（**测试没覆盖，测试绿≠无 bug**）、正常 TTL 写成 30。**主动提问**：「命中哨兵值是什么意思」→ 重讲穿透；**分歧**：用户认为内外两条 set 是两个分支 → 讲「缩进即大括号」+ 测试实际值 `"null"` 作铁证。中断点见 `4工程化/16Redis缓存/学习进度快照.md`，笔记见同目录 `notes.md`。 |
| 2026-11-13 | 16 Redis 缓存 ✅ 完成 | 练习 6/7 完成 + Review 收尾，学习项 16 完成。核心：Hash=一个 key 下多字段（Vue `reactive` 类比，`hset(key, mapping=dict)` 写 / `hgetall(key)` 读，值读出都是字符串，缺 key 返回 `{}`）；Sorted Set=存进去就按分数排好（`zadd(mapping={name: score})` 同名更新分数，`zrevrange(key, 0, 2)` 从高到低且**闭区间**）。踩坑：练习6 `hgetall(key, json.dumps(data))` 用读方法写 + 多传参数 + 不该再 json.dumps；练习7 `zdd` 手滑、key 写成 `'1cc'` 读写不一致；**测试自己的期望值写错**（bob 150 > carol 120，期望却写成 carol 在前）——用 `redis-cli zrange ... withscores` 看现场确认用户实现正确，第 2 次出现「Claude 手写期望值错误」（首次在学习项 13）。Review：练习1 参数写死、残留 TODO、练习4 冗余赋值、行尾空格/连续空行/单双引号/单行 if 全部清理。测试 7/7 全绿。笔记见 `4工程化/16Redis缓存/notes.md`。 |

| 2026-11-14 | 17 pytest ✅ 完成 | 练习 1–8 全通（13 个测试）+ demo 收尾。核心：pytest 靠命名收集（文件 `test_*.py` + 函数 `test_`，两条都满足）、assert 失败自动显示实际值、`pytest.raises(E, match=...)` 测异常、fixture 用 `yield` 分准备/清理（失败也清理）、scope=function 隔离会改数据的东西、fixture 可依赖 fixture（同一实例用 `is` 验证）、conftest.py 免 import 共享、parametrize 每组一个测试（for 循环第一组挂就停）、monkeypatch.setattr 替换外部依赖、MagicMock 的 return_value/assert_called_once_with/assert_not_called、mock 边界只 mock 外部系统不 mock 自写纯函数。踩坑：fixture 写进测试函数内部（fixture not found）、`FakeDB = {}` 覆盖类名、**`db.close` → `db.close()` → `db.closed` 三轮才改对（属性 vs 方法完全不知道，用户主动提问）**、`monkeypatch(...)` 漏 `.setattr`（MonkeyPatch not callable）、`practice.py` 跑目录不被收集（改名 test_practice.py，显式传路径会绕过命名规则）。Review：清理模板注释、PEP8 空行/import 分组。笔记见 `4工程化/17pytest/notes.md`。 |

| 2026-11-14 | 18 httpx + pytest ✅ 完成 | 练习 1–10 全通（12 个测试）+ Review。核心：TestClient 基于 httpx + ASGI transport，进程内直接调用 app，**不经过网络、不用起 uvicorn**，但路由/校验/依赖注入/中间件全是真的；`client.post` 除 url 外全是 keyword-only，`json=` 发 JSON、`data=` 发 form；`app.dependency_overrides[get_store] = lambda: store` 替换依赖（key 必须是函数对象、值必须可调用、`yield` 后 `clear()`，因为 app 是单例）；真实项目用独立测试库 + create_all/drop_all + 每测试 rollback；204 无 body 不能 `r.json()`；422=验证层（缺字段/必填头），401=认证失败；`getattr(obj, name)` 只取属性，第三个参数是兜底默认值，调用要 `getattr(client, method)(url)`。踩坑：`return Store` 返回类不是实例、override 给实例（not callable）、清理写成 `= None`、`r.josn` 拼写 + 少括号、`client.post(url, dict)` 位置参数 TypeError、练习 7 漏 DELETE 步骤 + `/todo/1` 少 s 导致「404 假阳性（测试通过≠行为正确）」。**Claude 出题错误**：`Header(...)` 必填导致缺头返回 422 而非 401，已改 app.py 为可选头 + 主动 401。Review：`r.json()` 复用为 body、引号/空格/空行、隔离测试补状态码断言。笔记见 `4工程化/18httpx-pytest/notes.md`。 |
| 2026-11-15 | 19 Nginx ✅ 完成 | 练习 1–5 全通（12 条断言）+ Review。环境：brew 装 nginx 1.31.8，练习目录 `4工程化/19Nginx/`（app.py 回声服务 + static + nginx.conf + check.py 自动起 2 个 uvicorn 和 nginx 跑断言）。核心：uvicorn=监听端口的服务器、FastAPI=ASGI 可调用对象，同进程共存；正向代理替客户端出头 vs 反向代理替服务器出头（判断标准：代理谁）；Nginx 五层结构 main/events/http/server/location；`proxy_pass` 末尾带 `/` 剥前缀（`/api/hello`→`/hello`）；`proxy_set_header Host/X-Real-IP/X-Forwarded-For`（XFF 用 `$proxy_add_x_forwarded_for` 追加不覆盖）；upstream 默认轮询、必须写在 http 块；location 优先级 `=` > `^~` > 正则（按书写顺序）> 最长前缀；`try_files $uri $uri/ /index.html` = Vue Router history 模式生产必备。探底：Vite proxy 答对（补充是 dev server 转发、同源所以没 CORS）；跳过「为何 uvicorn 前要有 Nginx」转而**主动提问 uvicorn 是什么**；检查题「uvicorn 崩了 app 还在吗」答成「uvicorn 不知道谁在监听」→ 纠正监听者就是 uvicorn；正/反向判断标准答对。踩坑：练习 4 `serve` 拼写 + `upstream{...};` 多分号；**练习 5 三轮才过**——`return "文本"` 裸字符串不合法、`return 200 "..."` 缺分号（报错行号漂到下一行 `}`）、`location /img` 没加 `^~` 被 `~* \.png$` 抢走、响应体写成正则表达式本身。Review：清理过时 TODO 注释、`/img`→`/img/`；指出正则抢 `/api/xxx.png` 的生产隐患。笔记见 `4工程化/19Nginx/notes.md`。 |
| 2026-11-18 | 阶段项目 工程化 Todo API · Task 1 ✅ 完成 | 新建 `eng_todo_db`，1A `config.py`（os.getenv + 默认值 + importlib.reload 测试）/ `database.py`（从 config 读 URL）→ 1B `models.py` 加 `password_hash`、`schemas.py`（72 = bcrypt 上限）、`security.py` 密钥从 config 读、Alembic 建表（`alembic_version = aa893607ca00`）→ 1C 拆包：`deps.py`（`auth_error` 返回异常对象、`get_current_user` 校验 type=access）、`routers/auth.py`、`routers/todos.py`（所有权 404）、`main.py` 组装。核心概念：config 是依赖树根、`database.py` 不 import models 防循环、`deps.py` 避免 router 互相依赖、`db.scalar`（一条或 None）vs `db.scalars`（结果集）、`exclude_unset` 区分「没传」和「传了 False」。**纠错链**：裸 `id`=内置函数静默 False、裸 `user_id`=NameError → 语句构造没赋值 `db.scalars(select)`=ArgumentError → `scalars` 当单条=`ResponseValidationError` → dict 直接 for=`too many values to unpack`（缺 `.items()`）→ `update_todo` 漏 404 判断=`setattr(None, ...)` → `delete_todo` 仍用 `scalars`=`UnmappedInstanceError`。**Claude 的锅**：练习 docstring 伪代码漏写 `models.Todo.` 前缀，误导用户照抄。Review：`smtp`→`stmt`、`create_todo` 手工构造 TodoRead 改为 `return todo`、行尾空格。**追加 Review**：登录/刷新改 `return dict`（`token_type` 由 response_model 默认值补）、抽出 `_get_owned_todo`、409/404 统一用 `status` 常量、关键字参数空格、注册加 `IntegrityError` + `rollback` + `from None` 并发兜底；注册提示拼写 `useranme alerady`（测试只断言状态码，未覆盖 detail）。**主动提问**：① 声明了 `response_model` 为什么还要 `return` 构造对象 → 回答「response_model 只校验/序列化/出文档，不生产数据」；② `=` 空格规则 → 绑定名字加空格、关键字参数不加、有注解的默认值加。笔记见 `4工程化/阶段项目-工程化TodoAPI/notes.md`。 |
| 2026-11-23 | 阶段项目 工程化 Todo API · Task 2 ✅ 完成 | 续上次（cache.py 已写好 12 断言全绿但路由未接）。本轮把缓存接进 `routers/todos.py`：单条/列表读路径 Cache-Aside、三种返回值（CACHE_MISS/None/dict）、写路径先 commit 再删缓存（POST 删列表、PATCH/DELETE 删单条+列表）。探底：三种返回值处理全对；PATCH 后要删列表 key 猜到了但**说不出原因** → 补讲「删所有装过这条数据的 key」。纠错链：`elselif`（还专门问正确拼写）→ `cache = cache.get_json(key)` **变量名覆盖模块** → `elif cache is None` 哨兵分支死代码 → `db.get(todo_id)` **丢了 user_id = IDOR**（用户跳过提问，Claude 直答）→ ORM 对象塞 Redis（TypeError）→ 末尾 `return cache_todo` 分叉不闭合。用户明确要求「直接把代码写好」后 Claude 完整实现并逐行讲解。端到端 11 步全绿：回填 ttl=300、PATCH 双删、B 读 A 的 404+哨兵 ttl=60、DELETE 双删、空列表 `[]` 也进缓存（验证不能用 `if cached:`）。Review：待抽 `_find_owned_todo` 消除重复查询。笔记见 `4工程化/阶段项目-工程化TodoAPI/notes.md` Task 2 段。 |
| 2026-11-23 | 阶段项目 工程化 Todo API · Task 3 ✅ 完成 | 测试体系 `tests/`：conftest（env 在 import 前设置 → eng_todo_test_db + Redis db14；prepare_database session 建表；clean_data 每测试 TRUNCATE todos + flushdb；client 覆盖 get_db；auth/other_auth session 注册一次；db_session 直连测试库）。32 个测试全绿（smoke 4 / auth 8 / todos 9 / cache 11）。关键知识点：TestClient=进程内集成测试；依赖覆盖；fixture scope 冲突（session 的 auth 依赖 users 不能被每测试清掉 → 只 TRUNCATE todos）；证明缓存命中的手法=绕过 API 直接改库再看 API 返回旧值；空列表 [] falsy 也要算缓存命中；`python -m pytest` 才能把 cwd 加进 sys.path。用户明确说不想学怎么写测试，只要求看知识点。笔记见 `4工程化/阶段项目-工程化TodoAPI/notes.md` Task 3 段。 |
| 2026-11-23 | 阶段项目 工程化 Todo API · Task 4 ✅ 完成 | 用户自己写 nginx.conf（我提供 TODO 骨架 + check.py 验证脚本）。配置：upstream todo_api 双实例 8001/8002、location /api/ `proxy_pass http://todo_api/`（尾斜杠剥前缀）、三件套 proxy_set_header、location / `try_files $uri $uri/ /index.html`。12 项断言全绿（静态 4 / API 转发 5 / 头透传 3 / 轮询 1）。纠错：**分号漏了 4 次**（每次 nginx 报错行号都漂到下一行，规律「报错行的上一行」）；`ocation` 拼写；proxy_pass 指 8000（没人监听 + upstream 失效）；三件套全缺；`try_files index index.html` 参数错（`index` 当文件名、缺前导 `/`）；**头名写成 X-Request-IP**（后端读 x-real-ip，HTTP 头名大小写不敏感但名字是契约）。笔记见 `4工程化/阶段项目-工程化TodoAPI/notes.md` Task 4 段。 |
| 2026-11-23 | 阶段项目 工程化 Todo API · Task 5 ✅ 完成 · 第四阶段收尾 ✅ | 新增 `.github/workflows/project-ci.yml`：services postgres:16 + redis:7（health check 等就绪）、env 指向容器、ruff lint 前置、pytest 32 测试。`requirements.txt` 锁版本。**关键修正**：conftest 把 env 从强行覆盖改为 `setdefault` —— 否则 CI 的 DATABASE_URL 被盖成本机 socket 必挂；ruff F401 用 `# noqa: F401` 标记 side-effect import。本地 lint+测试全绿后 push，GitHub run 45178185293 全部步骤 success（34 秒）。第四阶段 5 个学习项 + 阶段项目全部完成。 |
| 2026-11-15 | 20 CI/CD ✅ 完成 | 练习 1–4 完成，GitHub 真实运行 CI #1 全绿（test ✅ deploy ✅）。核心：CI=push 自动拉代码/装依赖/lint/test/build；CD 的 Continuous Delivery（自动到可发布，人工上线）vs Continuous Deployment（全自动），Vercel 默认属于后者；GitHub Actions 模型 workflow→job→steps，runner 是 GitHub 临时 Linux VM、用完即销毁，所以部署要用 SSH/镜像/self-hosted runner；steps 顺序执行且隐式 `if: success()`，某步失败后续跳过，`needs: test` 等的是成功，失败则下游 skipped；`if: always()/failure()`、`continue-on-error` 是反例开关；`uses` 用 action（必须带 @版本）、`with` 传参、`run: |` 写多行脚本；`${{ }}` 表达式、`secrets.XXX` 未配置时为空字符串不报错。探底：CI 跑在 GitHub 的 Linux 机器答对；CI/CD 定义全不知道 → 直接讲；Vercel 自动上线判为 Deployment 答对；检查题「step3 失败 step4/deploy 会不会跑」答「不会，不知道为什么」→ 补隐式 success 语义。踩坑：**打开 check.py 当练习文件找不到 on**（路径混淆）；练习 1 写成 `on: push, pull_request, workflow_dispatch` 被当成一个字符串；练习 2 `with:` 和 `-` 对齐导致 `expected <block end>` + `with: python-version: ...` 同行嵌套 key；用户明确要求直接给答案 → Claude 写完整份并逐段讲解。**Claude 自己的 bug**：`check.py --wait` 在首个 run 出现前直接返回，已修。验证方式：公开 API 轮询 `check.py --remote --wait`，无需 gh/token。笔记见 `4工程化/20CICD/notes.md`。 |
| 2026-11-24 | 21 Docker ✅ 完成 | 两个练习全绿（练习 1 Dockerfile 5 项断言，练习 2 compose 7 项断言）。核心：镜像只读层 + 容器可写层（写时复制）、**build 与 run 是分界线**（Dockerfile 的 RUN 进镜像，exec 手敲进可写层且删容器即失）、`-p 宿主机:容器` 与 `0.0.0.0`、Dockerfile 六行顺序 + 两次 COPY 的缓存收益（实测改代码后 0.0s vs 17.7s）、`--no-cache-dir`、`.dockerignore`（`.env` 分层后删不掉）、compose 服务名=内网 DNS、`depends_on: condition: service_healthy`（启动≠就绪）、命名卷 `down` 留数据 / `down -v` 清空。探底：Q1「直接 docker 启动」（项目根本没有 Dockerfile）、Q2 镜像/容器/VM「不知道」。纠错：误以为容器里 pip install 会进镜像（答「会的」）→ 主动追问「已装依赖和可写层怎么一会在一会不在」→ 讲清时机差异；误以为容器里 localhost 能连本地 PG（「应该可以吧，容器也会安装 pg 的」）→ 讲一容器一职责 + 服务名。练习 1 用户独立一次通过；练习 2 写了 `build ./app`、裸 `ports` 两处 YAML 语法错误后要求 Claude 写完整版。环境：Docker Hub 直连 DNS 污染偶发 i/o timeout（重试可过）。笔记见 `5架构设计/21Docker/notes.md`。 |
| 2026-11-27 | 22 Celery + Redis ✅ 完成 | 练习 1–6 全绿（eager）+ `check.py` 真实 worker 16 项全绿。核心：`async def` ≠ 后台任务（async 是进程内等待时切走，Celery 是交给另一拨进程）；broker（Redis db0）/ producer（`.delay`）/ worker（`--pool=solo`）/ result backend（Redis db1）；进程隔离 → 参数必须 JSON 可序列化、worker 自建 Session、传 id 不传 ORM 对象；`.delay` 只投递返回 `AsyncResult`，`.id` 是运单号，worker 没起也不报错只是 PENDING；`AsyncResult(task_id, app=app)` 要 app 是因为 backend 地址/序列化配置在 app 里；PENDING 三义（排队中 / 不存在 / worker 没起）；FAILURE 异常存 backend、`get(propagate=)`、`.traceback`；retry 不是循环而是重新投递，`bind=True`、`self.request.retries`、`raise self.retry`，每次重试是全新执行局部变量不保留；默认执行前 ack，`acks_late=True` + 幂等；beat 是第三个进程只投递不执行、生产只跑一个实例，`crontab(minute="*/5")`；eager 模式绕过 broker/worker 只验逻辑，真实行为看 check.py。探底：Q1 不会 → 直接讲；Q2 方向对 → 补 ack 语义；`todo_id` 答对。踩坑：练习1 任务体里写 `add.delay` 套娃且无 return；练习5 `tsak_id` 拼写、`return AsyncResult` 对象（500）、`celery.result.AsyncResult` NameError；练习4/6 明确说不会 → 用户要求下 Claude 直接写答案并逐行讲解。Claude 的锅：测试脚本在接口返回 null 时 `body.get` 崩溃（已修 `(resp.json() or {})`）、check 序列化用例参数个数不对先报 TypeError（改用 `fail_task.delay(object())`）、eager 结果默认不写 backend 需 `store_eager_result=True`。Review：GET 失败任务返回 `error` 字段（直接返回 Exception 会序列化 500），check.py 补 4 项 API 断言（16 项全绿）。笔记见 `5架构设计/22Celery/notes.md`。 |
| 2026-11-27 | 23 Monolith vs Microservices ✅ 完成 | 5 练习 21 项断言全绿。核心：微服务是**部署形态**不是技术，三判据（独立部署 / 独立库 / 网络调用）；`deploy_units>1 + 共库` = **分布式单体**（两头坏处都占），极端版 nanoservice；数据边界是最难的部分——不能 JOIN（技术上跨实例 + 设计上表结构变公共 API），绕法 API 组合 / 冗余 / 读模型 / BFF，**N+1 换到网络层**（批量接口一次拿、`.get` 降级）；微服务解决**组织问题**（发版阻塞 / 独立扩容 / 故障隔离），不解决烂代码（Conway's Law）；拆的信号 vs 伪信号；**纵向按业务能力切**，横向按 controller/service/dao 切把「分层当边界」；演进 Modular Monolith → Strangler Fig，不大爆炸重写；**进程隔离（uvicorn+Celery worker）≠ 微服务**，Redis/Nginx 是基础设施。探底两题全「不知道」→ 直接讲。检查题：判据（改一处全量部署）、A/B 方案坑、代码乱 vs 发版阻塞、进程隔离全答对；**切服务那题切法对但理由退回横向思维**（「因为都有独立 dao/controller/service」→ 纠正：那是结果不是依据，真正理由是业务能力/数据所有权/变更原因/能独立发版）；横切那题答「不知道」但自己正确说出请求路径 gateway→controller→service→dao，被点破「每个箭头都变成 HTTP」。练习：用户只写练习 1（嵌套 if 逻辑正确，Review 建议拍平 guard clause），2–5 要求 Claude 写并逐行讲解（`any` + set 成员判断、`get(key, False)` 可选字段、集合推导去重 + 一次批量 + 拼装、原地修改 + 幂等）。**课后追问**：容器字面量 `{a,b}` 是 set / 空 `{}` 是 dict（第 2 次卡住，第 14 项 CORS 也问过）；`all([])` 为 True 的真空真 + AND/OR 单位元；`{x for ...}` 集合推导式；**混淆「调用次数」与「单次请求里的 id 数量」**（以为 list 写法会多调几次接口，实为参数里重复 id 变多，1000 条 → 1000 个 id 撞 `max_ids`）。笔记见 `5架构设计/23MonolithVsMicroservices/notes.md`。 |
| 2026-11-28 | 24 Database Indexes ✅ 完成 | 8 练习全绿（连跑两次可重复）。环境：`index_practice_db` + `big_todos` 100 万行（user_id 1..10000 每人 100 行、done 99 万 true / 1 万 false）。核心：B-Tree 矮胖（百万行 3~4 层）、索引存列值+行位置要回表、主键/UNIQUE 自动建索引；EXPLAIN ANALYZE 关键指标（cost / rows 估算 vs actual / width / actual time / loops / Filter 与 Rows Removed / Index Cond / Buffers / Planning vs Execution）；**loops 是每次循环平均值，总行数 = rows × loops**（用户答 2500，正确 500）；选择性（done=true 99% → Seq Scan 54.9ms，done=false 1% → Index Scan 9.1ms）；复合索引最左前缀；函数包裹列失效；ORDER BY LIMIT 27.7ms→0.07ms。实测：user_id=42 建索引 42.6ms→0.15ms。**应用题纠错**：列表 `WHERE user_id=? AND done=false ORDER BY created_at DESC LIMIT 20` 用户答「done 建部分索引 + created_at 建索引」，漏了 user_id 且两条单列索引无法提供排序 → 正确是一条部分复合 `(user_id, created_at DESC) WHERE done=false`，等值列在前、排序列在后、常量进 WHERE。FK 列不自动建索引（项目 `todos.user_id` 缺索引）；单条 `id+user_id` 主键够用；删用户需要 `todos(user_id)`。用户中途质疑「这章没应用」，用分页列表 / FK 索引 / 唯一查询 / 后台状态扫描 / 线上慢查询排查 + 不该建索引的场景回应。笔记见 `5架构设计/24DatabaseIndexes/notes.md`。 |
| 2026-11-30 | 25 MongoDB ✅ 完成 | 8 练习 31 项断言全绿。环境：Docker `mongo:7` 容器 `mongo-practice`（启动前需先开 Docker Desktop）+ motor 3.7.1 / pymongo 4.20.2。核心：文档模型（嵌套/数组、无预定义 schema、不写 `_id` 自动生成 ObjectId）；何时选 Mongo（schema 易变 / 文档聚合体 / 海量只追加 vs 强事务 / 多表 JOIN 用 PG）；embed vs reference（一起读 / 一对少量 / 快照 → embed；无限增长 / 独立分页删改 / 共享实体 → reference；冗余三策略：写时同步 `update_many` / 只存 id 二次查询 / 快照语义）；motor 三件套 client/db/collection + 建对象不真连；查询操作符（数组直接写值、点路径、`$gte`、`$exists`）；更新必须 `$set`/`$push`/`$pull`/`$inc`（不带操作符会整文档替换）；聚合管道 `$match` → `$group`（`$group` 只有 `_id` 分组键 + 累加器）；应用层 JOIN + ObjectId 类型一致。**探底 Q1/Q2 全「不知道」→ 直接讲；后续建模三判断（标签/评论/订单快照）和选型三题（日志/提现/权限）全对**。踩坑：练习 1 `db.inserted_id({...})` 把结果对象属性当函数、key 没加引号（讲解后第二次又写 `coc = inserted_id(...)`，直接给答案）；练习 2 漏 `await`；练习 3 函数体空 SyntaxError；`Ture` 拼写；**聚合三连错**——① 重复 `_id` key 静默覆盖 + `"owner.username"` 缺 `$`（全归一组）② `_id2` 报 `must be an accumulator object` ③ `"$done and $owner.username"` → `_id: None` 一组，根因是没建立「pipeline = 多阶段、一个 dict 干一件事」的模型，用 JS `filter().reduce()` + Excel 透视表类比纠正，最后仍卡 → 直接给答案。**薄弱：聚合管道需再练**；dict 重复 key 静默覆盖第 3+ 次；ObjectId 与字符串不能混查。笔记见 `5架构设计/25MongoDB/notes.md`。 |
| 2026-12-08 | 阶段项目 实时协作 Todo · Task 5 ✅ 完成 · **第五阶段收尾 ✅** | Docker Compose 六服务编排，check_task5.py **17 项全绿**。核心：`postgres` / `redis` / `migrate`（一次性）/ `api` / `worker` / `beat`；容器间用服务名当主机名；`healthcheck` + `condition: service_healthy`（启动≠就绪）；`migrate` 跑 `alembic upgrade head` 后退出，api/worker/beat 用 `service_completed_successfully` 等它，保证建表先于业务进程；宿主机端口避开本机 5432/6379 → 5433/6380；Dockerfile 六指令 + 层缓存，单镜像打四个 tag（多服务只差 command）；env 用 YAML 锚点 `&app-env` / `*app-env` 复用。端到端验证：六服务状态 → API → 注册/建清单/建到期 todo → 通过真实 broker 投递 `scan_due_todos` → 宿主机订阅容器 Redis(6380) 收到 reminder → 容器 PG 里 `reminded=true`。**踩坑**：Dockerfile `COPY requirements.txt` 缺目标路径；`docker compose up --build` 在中文路径报 `failed to dial gRPC ... x-docker-expose-session-sharedkey ... non-printable ASCII characters` —— Compose v5 的 **bake** 在非 ASCII 路径下的 bug（普通 `docker build` 对照实验正常），绕过：`docker build -t todo-api .` + `docker tag` 四个镜像 + `docker compose up -d --no-build`。项目笔记见 `5架构设计/阶段项目-实时协作Todo/notes.md`。 |
| 2026-12-08 | 阶段项目 实时协作 Todo · Task 4 ✅ 完成 | Celery 到期提醒，check_task4.py **12 项全绿**。核心：Beat 每 60 秒投递 `scan_due_todos`，worker 独立进程执行；查询四条件 `done=false / reminded=false / due_at 非空 / due_at<=now`；**先标记 reminded=True + commit，再逐条 publish_event("reminder")** —— 先发后提交会下一轮重复提醒；worker 拿不到 API 进程的 WS 连接，只能走 Redis Pub/Sub（复用 Task 3 的桥）；`TodoRead.model_validate(...).model_dump(mode="json")` 先攒进 payloads，commit 后逐条发；Session 用 try/finally 关闭。**踩坑**：第一版把循环变量残留到最后一条，多条到期只发一条；空列表时 `todo` 未定义 → `UnboundLocalError`；缺 `return`（count=None）；缺 finally；发布时又对已转好的 dict 做了一次 `model_validate`（多余，已清理）。检查用 `task.apply()` 同步执行（不启 worker），验证首次 1 条、二次 0 条、三条 reminded 状态正确。 |
| 2026-12-08 | 阶段项目 实时协作 Todo · Task 3 ✅ 完成 | WebSocket 实时同步，check_task3.py **17 项全绿**。核心：WS 端点 `accept()` 先行 → query token 验签 → `list_members` 成员校验，失败 `close(1008)`（先 accept 才能把关闭码传给客户端）；ConnectionManager `rooms[list_id]`，broadcast 遍历 `list()` 拷贝 + 单连接失败 `except Exception` 隔离并 disconnect；HTTP 不直接调 manager，统一 `publish_event` → Redis 频道 `collab:events` → 每进程 `start_listener`（lifespan 启停）→ `broadcast_to_room`，单进程也走同一条链路，Task 4 的 Celery 直接复用；事件契约 `todo.created/updated/deleted`，commit 之后发布，ORM 用 `TodoRead.model_validate(...).model_dump(mode="json")`。**踩坑**：TODO1 connect 与端点**双 accept** → `RuntimeError: Expected ASGI message ... but got 'websocket.accept'`（用最小实验复现）；`ws.remove()` 不存在（应复用 `disconnect`）；裸 `except:` 会吞 `asyncio.CancelledError` 导致关闭卡住；`conns.len()`（JS 思维，应 `not conns`）；事件类型写成 `todo.update`（契约是 `todo.updated`）；`return await websocket.close(...);` 行尾分号。修法：accept 归端点，manager.connect 只登记房间。 |
| 2026-12-08 | 阶段项目 实时协作 Todo · Task 2 ✅ 完成 | 清单/成员/todo 共 9 个接口 + 3 个索引，check_task2.py **44 项全绿**。核心：权限两层 `get_member_list`（非成员 404，不泄露存在性）/ `get_owner_list`（成员非 owner 403）；设计 A 让 GET /lists 只需按 user_id join 成员表；创建清单 `add → flush（拿 todo_list.id）→ 插 owner 成员行 → commit`；todo 嵌套路由 + `_get_todo(id, list_id)` 防 IDOR；`db.scalar`（单条）vs `db.scalars().all()`（结果集）；联合主键 `db.get(ListMember, (list_id, user_id))`；`exclude_unset` 区分「没传」与「传 null」；索引：`list_members(user_id)` 补最左前缀、`todos(list_id)`、到期部分索引 `WHERE done = false AND due_at IS NOT NULL`。**用户主动提问**：get_member_list 干啥（用 Vue 路由守卫类比）、join 语句看不懂（用 join 后的临时大表逐行推演）、「清单 id 和 owner_id 一匹配就行」（混淆 owner 与成员，用 Bob 被拒反例讲）、「直接查所有有我的清单」（区分单张 vs 全部）。**踩坑**：TODO1 漏 `return`；TODO2 try/except 把自己抛的 403 吞成 404 + 裸 `except`；TODO3 `list_id = db.flush()`（flush 返回 None）；TODO4 `db.scalar(stmt).all()`（应为 `scalars`）；TODO7 列表推导卡住；TODO11 `db.refresg`、TODO12 `stmt.shere` 拼写；索引名少 s；`__table_args__` 单元素漏逗号 → `ArgumentError: must be a tuple`；Todo 类两个 `__table_args__` 后者覆盖前者。迁移 `eaf5e36ee79d`（3 个索引，部分索引带 postgresql_where）。 |
| 2026-12-04 | 阶段项目 实时协作 Todo · Task 1 ✅ 完成 | 新建 `collab_todo_db`，`5架构设计/阶段项目-实时协作Todo/`。核心：共享清单 = 多对多，`list_members` 用 `(list_id, user_id)` 联合主键天然防重复；`todos` 同时有 `list_id`（属于哪张清单）和 `created_by`（谁加的），与 `todo_lists.owner_id` 三者分工；`due_at` 用 `DateTime(timezone=True)`，`reminded` 标记提醒已发防重复推送；relationship 三向镜像（User.owned_lists ↔ TodoList.owner、TodoList.members ↔ ListMember.list、TodoList.todos ↔ Todo.list、ListMember.user ↔ User.memberships）+ `cascade="all, delete-orphan"`。**设计选择 A**：owner 也写入 `list_members`，权限判断统一为「成员行是否存在」，`owner_id` 只用于管理员操作。探底：Q2 HTTP→WS 推送链路答对、Q3 跨进程用 Redis Pub/Sub 答对；但看不懂表关系图，用具体数据行 + `list_id`/`created_by` 例子讲透。踩坑：`ForeignKey("user.id")` 单复数（表名 users，不是类名 User），导致两条测试连锁失败。用户主动要求逐个解释四个模型（含 owned_lists 是 TodoList、memberships 是 ListMember 的形状差异）。Alembic autogenerate → upgrade → psql 验证四表 + 联合主键 + FK + `joined_at DEFAULT now()`，check_task1.py 全绿。 |
| 2026-12-01 | 26 WebSockets ✅ 完成 | 6 练习 18 项断言全绿 + Review。环境：FastAPI 0.141 / starlette 1.6 / TestClient.websocket_connect。核心：WS 起点是带 `Upgrade: websocket` 的 HTTP 请求，`101 Switching Protocols` 后 TCP 连接被征用为全双工帧通道（keep-alive 也解决不了"服务器主动推"）；FastAPI 端点 accept 必须先、函数体=连接一生、`while True` 常态、`WebSocketDisconnect` 是正常退出；**函数 return → 前端 onclose(1000)** 不是 onerror（用户猜错）；ConnectionManager 的 active 存**连接对象本身**（用户先答"客户端 id"）、broadcast 遍历 `list()` 拷贝；房间 dict[str, list] + `setdefault` 取或建；**`get(room, []).append` 只读不写、静默失效**（用户不知道）；浏览器 WS API 不能带 Authorization 头 → query token / cookie / 首消息，先 accept 再 `close(1008)` 客户端才拿得到关闭码；HTTP POST 与 WS 端点共享进程内 manager；多 worker 时内存表互不可见（用户答"不知道 B 能不能收到"）→ Redis Pub/Sub，用户能完整复述路径；sticky session 不解决跨进程广播。踩坑：练习2 JS 迁移四连（`push` / `accept()` 未 await 且存 None / `pop(值)` / `send_text` 缺 await）；练习3 同名对象拿错（类内用模块级 `rooms` 实例、`self.disconnect(self, ws)`、`rooms.remove(room)`）+ 房间覆盖赋值 + get/setdefault 分不清；问"leave 看不懂"→ 用 red 房间 A/B 逐行走；练习4、练习5 后半、练习6 用户说不会写 → Claude 补写并讲解（建议遮住练习6默写）。**Claude 的锅**：未实现端点不 accept 导致 TestClient 挂死 120s，已给每个测试加 `signal.alarm(5)` 超时。笔记见 `5架构设计/26WebSockets/notes.md`。 |
| 2026-12-09 | 27 structlog ✅ 完成 · 第六阶段开篇 | 6 练习全绿 + FastAPI 集成 `check.py` **26 项断言全绿**。环境：`structlog 26.1.0`（装进项目 `.venv`）。核心：日志 = 带级别/时间戳/结构化字段的事件，`print` 只是文本；`bind` **返回新 logger**（不可变链，父级不被污染）；`**fields` 打包/拆包对称（定义收、调用拆）；`configure` 两件事——processors 链（dict 依次变形，Renderer 最后变字符串）与 wrapper_class（`make_filtering_bound_logger` 把低于级别的方法换成**直接 return None**，不是打完再过滤）；processor 签名 `(logger, method_name, event_dict)`，返回 dict/str/`DropEvent`；`redact` 脱敏用推导式**新建** dict 不改入参；`bound_contextvars` 靠 contextvars 在**打日志那一刻**查当前上下文，退出 with 自动清理，前提是链里有 `merge_contextvars`；`log.exception` 必须在 except 内调用，要 `format_exc_info` 才把 traceback 变成 `exception` 字段；`ConsoleRenderer` 开发 / `JSONRenderer` 生产；集成：中间件 `clear → bind_contextvars(request_id, method, path) → try/except/else/finally`，成功打 request_finished + 回显 `X-Request-ID`，异常打 request_failed + traceback，finally 清上下文，请求之间互不串。**探底 Q1/Q2 全「不知道」、bind 题「不清楚」、空转检查题「不知道」→ 均直接讲解**。练习 1 三轮才过（get_logger 新建忽略 base → `bind(base)` 位置参数 TypeError → `for key,val in fields` 解包失败 → 返回值丢失），根因是没建立「复制+返回」与 `**` 拆包模型，最后 Claude 写出 `base.bind(**fields)` 讲透；练习 2 用户要求 Claude 写后说「看不懂」→ 拆四块积木分别实跑（StringIO+redirect、getattr 级别数字、configure 过滤、reset_defaults）；练习 3–6 用户要求 Claude 写并逐行讲。**Claude 自己的错**：说「logger 必须在 with 内创建」不准确——get_logger/bind 是懒代理，第一次打日志才创建 PrintLogger，且 `file is stdout` 时渲染取当前 sys.stdout，只要打日志动作在 with 内即可，已向用户更正。踩坑：`bind(fields)` 位置参数、dict 遍历只得 key、bind 返回值丢弃、processor 不能直接塞 `list.append`、JSONRenderer 要先实例化、无 merge_contextvars 字段不出现、无 format_exc_info 看不到 traceback、测试间不 reset_defaults 全局配置污染。笔记见 `6生产就绪/27structlog/notes.md`。 |
| 2026-12-11 | 28 Prometheus + Grafana ✅ 完成 | 练习 1–7 全绿（18 项断言）+ **真实 Prometheus/Grafana 栈 check.py 10 项全绿**。核心：监控四大黄金信号（Latency/Traffic/Errors/Saturation）；日志=明细小票、指标=汇总账本（贵/慢/存不久）；Counter 只增、Gauge 可增可减、Histogram 累计桶、Summary 客户端分位；判据「会不会下降」；exposition 三要素（名字+labels+值），`le` 是 ≤ 且桶累计，`+Inf` = `_count`；rate=增长量/秒且 `curr<prev` 视为重启；P95=第一个累计 ≥95% 的桶（真实实现桶内插值）；Prometheus 是 **pull**，`up` 自动生成（1 活 / 0 抓不到）；PromQL `sum by (path) rate()`、5xx 占比、`histogram_quantile(0.95, sum by (le) ...)`；Grafana=可视化外壳（数据源/面板/仪表盘/告警）。**探底 Q1/Q2 全不知道 → 直接讲**；概念错题：活跃 WS 连接数答 Counter（应为 Gauge，没意识到会断开下降）；「日志为何不能当指标」答不出；练习 1/2/7 用户明确要求 Claude 写并逐行讲；练习 3/5/6 一次做对；练习 4 拼写 `startswidth` + 行尾空格；主动提问 HELP 行、`registry=registry`、空行/# 注释跳过写法；检查题 up=0 vs Counter 不涨答对。环境：WSL 无 pip/ensurepip/Docker → 装 uv + `.venv`（Python 3.10），下载 Prometheus 3.16.0 + Grafana 11.5.2 独立二进制到 `~/.local/opt/monitoring/`；app.py / load.py / prometheus.yml / grafana provisioning / start_demo.sh / stop_demo.sh；现场演示 kill 服务 up 1→0→1。Claude 的锅：测试块多调一次 /hello（计数错）、load.py 只捕获 URLError 被 ConnectionResetError 崩掉（改 OSError）、旧 uvicorn 子进程占端口。笔记见 `6生产就绪/28PrometheusGrafana/notes.md`。 |
| 2026-12-17 | 29 Circuit Breaker ✅ 完成 | 8 道练习、35/35 项测试通过。由 Todo 等待下游理解级联故障，区分重试次数和尝试次数、固定退避和随机上限。修正清零后仍自增、open 到期不放行、试探失败漏切回 open、实例方法调用缺 now 等问题。综合练习中理解 except 内 return 会结束函数，拒绝不记结果，放行后只记录一次最终结果。同步模拟下游与时钟。提问、逐次纠错和复测时间线见[学习笔记](6生产就绪/29CircuitBreaker/notes.md)。 |
| 2026-12-19 | 30 Rate Limiting ✅ 完成 | 6 道练习、27/27 项测试通过。纠正固定窗口 TTL 写死、放行分支漏 return、Lua 范围边界与 ZADD 参数顺序。用 ZSet 记录唯一请求，放行后刷新 TTL。20 个并发请求争最后 1 个名额，仅放行 1 个。slowapi 按用户 ID 与 HTTP 方法计数。练习 6 两个应用共享额度，A → B → A 返回 200、200、429。讨论 Pub/Sub 漏消息，四进程实测共享 Redis 将放行数从 400 降至 100。[学习笔记与纠错记录](6生产就绪/30RateLimiting/notes.md) |
| 2026-12-20 | 31 Kubernetes · 练习 1–2 ✅ | 从 Todo API 多副本理解调谐。正确推演 3 → 5 → 2 的扩缩容，独立实现 plan_replicas，6/6 项测试通过，涵盖从零扩容、缩容到零和零副本保持不变。练习 2 最初遍历 pod.spec，漏取 containers 且用点号访问字典。补上 containers、改用 item.get("name") 后仍在 pod.spec 报 AttributeError，最终改用 pod["spec"]["containers"] 按顺序读取容器，3/3 项测试通过。 |
| 2026-12-20 | 31 Kubernetes · 练习 3 ✅ | Service 标签匹配 7/7 项通过。直接遍历 selector 时尝试解包字符串键导致 ValueError，改用 selector.items() 按 key、val 顺序取值。用 labels.get(key) 处理缺失标签，遇到不匹配立即返回 False，全部匹配才返回 True。 |
| 2026-12-20 | 31 Kubernetes · 练习 4 ✅ | 能定位 todo 与 todo-api 标签不匹配。初次把显式访问端口 8080 写成 80，复练正确区分 Service 入口 9000 和 FastAPI 监听端口 8000。独立完成 service.yaml，selector、port、targetPort 三项本地检查通过，尚未在集群中验证。 |
| 2026-12-20 | 31 Kubernetes · 练习 5 ✅ | 起初把 Deployment 的 matchLabels 当成 Service 的选择器。通过 kind 区分两份配置，理解两个选择器独立匹配 Pod 标签，额外的 env 标签不影响匹配。独立完成 deployment.yaml，7/7 项本地检查通过。尚未部署，检查时 Docker daemon 无法连接，kubectl 未列出任何 context。 |
| 2026-12-20 | 31 Kubernetes · 部署准备 | 理解 kubectl 是客户端、节点失联后的副本补建。讨论一个容器运行多个应用与多 Worker 的区别。正确推算 3 个副本 × 4 个 Worker 各自限流 100 次会合计放行 1200 次，提出用 Redis 共享额度。 |
| 2026-12-20 | 31 Kubernetes · 构建镜像 | 回顾 docker build -t todo-api:v1 .，能说明 Dockerfile → 镜像 → 容器的关系。在 app/ 中构建只读 FastAPI 示例，实测同一镜像启动的两个容器返回相同的版本和不同的 hostname。已清理临时容器，尚未部署到 K8s。 |
| 2026-12-20 | 31 Kubernetes · 集群实战 | 理解同一台 Mac 上的 Kind 节点共享宿主机故障风险。用章节目录下的 runtime/kind v0.30.0 创建 todo31 单节点集群，kubectl context 为 kind-todo31。导入 docker.io/library/todo-api:v1 并应用两份 YAML。部署完成后首个请求连接被拒，检查日志确认三个 Uvicorn 均已监听 8000，随后通过集群内 http://todo-service:9000/todos 连续访问 18 次全部成功，三个 Pod 各响应 6 次。尚未配置 readinessProbe，首次失败原因未单独验证。 |
| 2026-12-20 | 31 Kubernetes · Pod 自愈 ✅ | 手动删除 8gxr9（10.244.0.6），用 kubectl get pods -o wide -w 观察旧 Pod 仍在 Terminating 时新 Pod ds962 已进入 Pending，随后被调度、创建容器，AGE 1s 时显示 Running。复查 Deployment 恢复 3/3，EndpointSlice 已移除旧 IP 并纳入 10.244.0.8，新 Pod 收到 12 次 Service 请求中的 4 次。 |
| 2026-12-20 | 31 Kubernetes · 扩容 ✅ | 用 kubectl scale 从 3 扩到 5，新增 fdssl 和 w6r92。起初认为本地文件也会更新。实查集群期望 5、就绪 5，本地 deployment.yaml 仍为 3。服务端预演重新 apply 会将期望改回 3，预演后集群仍为 5/5。 |
| 2026-12-20 | 31 Kubernetes · 缩容 ✅ | 重新执行 kubectl apply -f deployment.yaml，询问 configured 是否正常。它表示已有资源的配置已更新，缩容结果需另行查验。实查期望、就绪、可用副本数均为 3，fdssl 和 w6r92 已移除。 |
| 2026-12-20 | 31 Kubernetes · 探针 | 起初认为 readinessProbe 失败会重启容器，随后正确选择 livenessProbe 处理应用死锁。实测 v1 的 /health 返回 404，/todos 返回 200。练习 6 使用无外部依赖的只读示例接口。 |
| 2026-12-20 | 31 Kubernetes · 练习 6 ✅ | 在容器下配置两个 HTTP 探针，访问 8000 端口的 /todos，检查间隔分别为 5 秒和 10 秒，失败阈值均为 3。8/8 项探针测试通过，kubectl apply --dry-run=server --validate=strict 预检成功，尚未应用。 |
| 2026-12-20 | 31 Kubernetes · 滚动更新 ✅ | 应用探针配置后观察到先创建新 Pod。镜像仍为 todo-api:v1，模板变化触发新 ReplicaSet 685494dc75 从 0 扩到 3，旧 ReplicaSet 7ff697df47 从 3 缩到 0。首个新 Pod tvxvp 的创建、容器启动、就绪分别发生在 19:54:35、36、37，最终 3/3 就绪。 |
| 2026-12-20 | 31 Kubernetes ✅ 完成 | 6 道练习，34 项本地测试通过。正确判断首个新 Pod 未就绪时保留 3 个健康旧副本。独立命名空间中仅将新模板的 readiness 路径改成 /health，实测返回 404，新 Pod 为 Running 0/1，旧副本处理全部 12 次请求。临时命名空间已清理。[学习笔记与纠错记录](6生产就绪/31Kubernetes/notes.md) |

---

## 🔄 进度更新规则

1. **开始学一项**：将 ⬜ 改为 🔄
2. **完成一项**：将 🔄 改为 ✅，填写完成日期
3. **阶段项目完成**：在阶段项目表中标记 ✅
4. **更新「当前状态」表**：每次会话结束前更新当前阶段、当前学习项、总进度
5. **写学习日志**：至少写一行，记录今天的收获
