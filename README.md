# 从前端到全栈 · Python + FastAPI

我用同一个 Todo 项目学后端，从命令行工具写到多人实时协作服务。这里保留了 **6 个版本的源码**，以及 6 个 Python 预科主题和 32 个后端学习项的练习与笔记。

[前端转全栈学习路线](FRONTEND_TO_FULLSTACK.md) · [完整后端路线图](BACKEND_ROADMAP_2026.md) · [学习进度与日志](PROGRESS.md)

## 项目与学习路线

| 阶段 | 项目 | 主要内容 |
| --- | --- | --- |
| 0 · Python 入门 | [命令行 Todo](0python语言速通/阶段项目-CLI-Todo/) | 命令行操作、JSON 文件存储 |
| 1 · API 设计 | [内存版 API](1api设计/阶段项目-FastAPI-Todo-API/) | FastAPI 路由、请求校验、增删改查与分页 |
| 2 · 数据持久化 | [数据库版 API](2数据持久化/pg_todo_api/) | PostgreSQL、SQLAlchemy 建模、Alembic 迁移 |
| 3 · 认证与权限 | [认证版 API](3认证安全/阶段项目-认证TodoAPI/) | 注册登录、JWT 鉴权、用户数据隔离 |
| 4 · 工程化 | [工程化 API](4工程化/阶段项目-工程化TodoAPI/) | Redis 缓存、pytest、Nginx、GitHub Actions |
| 5 · 架构设计 | [实时协作 Todo](5架构设计/阶段项目-实时协作Todo/) | WebSocket 同步、Celery 到期提醒、Docker Compose |
| 6 · 生产就绪 | [专题练习](6生产就绪/) | 日志与监控、熔断、限流、Kubernetes、系统设计 |

**系统设计案例** · [短链接](6生产就绪/32SystemDesign/architecture.md) · [关注信息流](6生产就绪/32SystemDesign/feed-architecture.md) · [一对一即时聊天](6生产就绪/32SystemDesign/chat-architecture.md) · [配套练习](6生产就绪/32SystemDesign/practice.py)

多数章节可以对照 `practice.py` 看实现和测试，读 `notes.md` 了解思路、前端类比和踩坑记录。

## 快速上手

用 Python 3.12 运行内存版 API，无需数据库。以下命令适用于 macOS 和 Linux。

```bash
git clone https://github.com/lr6/backend_ai.git
cd backend_ai
python3 -m venv .venv
source .venv/bin/activate
python -m pip install fastapi uvicorn httpx

cd 1api设计/阶段项目-FastAPI-Todo-API
python main.py  # 运行 18 项接口检查
python -m uvicorn main:app --reload
```

打开 [Swagger UI](http://127.0.0.1:8000/docs)，用 `POST /todos` 创建待办，再用 `GET /todos` 查看列表。服务重启后数据会清空。

其他项目请参考各自目录的说明。部分测试会清理数据，请使用独立的 PostgreSQL 和 Redis 练习库。
