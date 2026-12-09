"""
第六阶段 · 27 structlog — FastAPI 集成 demo

运行验证: python check.py
手动起服务: uvicorn app:app --reload
"""

import logging
import time
import uuid

import structlog
from fastapi import FastAPI, Request
from structlog.contextvars import bind_contextvars, clear_contextvars

# 生产式配置：JSON 输出 + 级别过滤 + 上下文合并
structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,      # contextvars → event_dict
        structlog.processors.add_log_level,           # 加 level 字段
        structlog.processors.TimeStamper(fmt="iso"),  # 加时间戳
        structlog.processors.format_exc_info,         # exc_info → traceback 字符串
        structlog.processors.JSONRenderer(),          # 最后渲染成一行 JSON
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
)

log = structlog.get_logger()
app = FastAPI()


@app.middleware("http")
async def request_context(request: Request, call_next):
    """给每个请求绑定 request_id，并在结束时清理上下文。"""
    clear_contextvars()  # 兜底：清掉上一次请求可能残留的字段

    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
    bind_contextvars(request_id=request_id, method=request.method, path=request.url.path)

    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        # 异常路径：日志自动带 request_id / method / path
        log.exception("request_failed")
        raise
    else:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        log.info("request_finished", status=response.status_code, duration_ms=duration_ms)
        response.headers["x-request-id"] = request_id
        return response
    finally:
        clear_contextvars()


@app.get("/hello")
async def hello():
    log.info("hello", user_id=42)  # 没有传 request_id，但会自动带上
    return {"ok": True}


@app.get("/boom")
async def boom():
    1 / 0
