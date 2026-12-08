"""
第五阶段 · 阶段项目 · Task 1 — config.py
配置集中：环境变量只在这一处读取，其它模块 import 这里。

依赖方向：config.py 是依赖树的根，不 import 项目里任何其它模块。

Task 4 会在这里补上 Celery 的 broker / backend 地址和 Pub/Sub 频道名。
"""

import os

# 本项目的数据库（和之前的 eng_todo_db / auth_todo_db 隔离）
DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql+psycopg:///collab_todo_db")

# Redis：缓存、Pub/Sub、后面 Celery 的 broker 都用它
REDIS_URL: str = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")

# JWT 签名密钥（部署时必须用环境变量覆盖）
SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-only-secret-change-me")

# Celery：broker 收任务（Redis db0），backend 存结果（Redis db1）
CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "redis://127.0.0.1:6379/0")
CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", "redis://127.0.0.1:6379/1")
