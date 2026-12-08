"""
第五阶段 · 阶段项目 · Task 4 — celery_app.py
Celery 实例 + Beat 定时表（不用改）

- broker  = 任务收件箱（Redis db0）
- backend = 任务结果回执箱（Redis db1）
- include = ["tasks"]：worker 启动时导入 tasks.py，任务才会注册

本地启动：
    ../../.venv/bin/celery -A celery_app worker --loglevel=info --pool=solo
    ../../.venv/bin/celery -A celery_app beat --loglevel=info
（worker 和 beat 是两个进程；beat 只负责按时间投递，执行的是 worker）
"""

from celery import Celery

import config

celery_app = Celery(
    "collab",
    broker=config.CELERY_BROKER_URL,
    backend=config.CELERY_RESULT_BACKEND,
    include=["tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    # due_at 存的是 UTC 时间，扫描也用 UTC，二者必须一致
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "scan-due-todos-every-minute": {
            "task": "tasks.scan_due_todos",
            "schedule": 60.0,   # 每 60 秒跑一次
        },
    },
)
