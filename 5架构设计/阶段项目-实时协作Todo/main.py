"""
第五阶段 · 阶段项目 · Task 3 — main.py
组装 app。

lifespan 负责启动/关闭 Redis 事件监听任务：
    启动 → start_listener（订阅 + 创建后台任务）
    关闭 → cancel 任务（取消订阅、关连接）
这个任务负责把 Redis 频道里的事件转给本进程的 WebSocket 连接。
"""

import asyncio
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

import events
import models
import schemas
from deps import get_current_user
from routers import auth, lists, todos
from ws import manager, router as ws_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = await events.start_listener(manager)
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


app = FastAPI(title="Collab Todo API", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(lists.router)
app.include_router(todos.router)
app.include_router(ws_router)


@app.get("/users/me", response_model=schemas.UserRead, tags=["users"])
def read_me(current_user: models.User = Depends(get_current_user)):
    return current_user
