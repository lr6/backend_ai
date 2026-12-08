"""
第五阶段 · 阶段项目 · Task 3 — events.py
跨进程事件总线：Redis Pub/Sub

为什么需要它：
    HTTP 路由和 WS 连接可能在不同的进程（多 worker），Celery worker 更是独立进程。
    谁都没法直接调用别人内存里的 WebSocket 对象。
    统一做法：事件发到 Redis 频道 → 每个 API 进程有一个监听任务 →
    收到后广播给自己进程里的 WS 连接。

    单进程时这条链路也照跑：HTTP → Redis → 本进程监听 → WS。
    Task 4 的 Celery 只需要调用 publish_event，不用改这里。

发布端用同步客户端（HTTP 路由是 sync def，跑在线程池里）；
监听端用异步客户端（在 FastAPI 的事件循环里跑）。
"""

import asyncio
import json

import redis
import redis.asyncio as aioredis

import config

# 所有清单事件走同一个频道；消息里带 list_id 决定广播给哪个房间
CHANNEL = "collab:events"

redis_client = redis.Redis.from_url(config.REDIS_URL, decode_responses=True)


def publish_event(list_id: int, event: dict) -> None:
    """
    往 Redis 频道发一条事件。

    payload 形如 {"list_id": 10, "type": "todo.created", "todo": {...}}
    """
    payload = {"list_id": list_id, **event}
    redis_client.publish(CHANNEL, json.dumps(payload, default=str))


async def start_listener(manager) -> asyncio.Task:
    """
    订阅频道并启动监听任务，返回 Task（lifespan 关闭时要 cancel）。

    先 await subscribe 再返回，保证「任务返回时订阅已经生效」，
    避免应用刚启动、第一条消息到达时还没人收的竞态。
    """
    client = aioredis.from_url(config.REDIS_URL, decode_responses=True)
    pubsub = client.pubsub()
    await pubsub.subscribe(CHANNEL)
    return asyncio.create_task(_listen(pubsub, client, manager))


async def _listen(pubsub, client, manager) -> None:
    """收到事件 → 转给本进程里的 room 广播。任务被 cancel 时收尾。"""
    try:
        async for message in pubsub.listen():
            if message["type"] != "message":
                continue
            data = json.loads(message["data"])
            await manager.broadcast_to_room(str(data["list_id"]), data)
    finally:
        await pubsub.unsubscribe(CHANNEL)
        await client.aclose()
