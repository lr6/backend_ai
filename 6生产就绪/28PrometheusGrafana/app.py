"""
28 Prometheus + Grafana 演示服务

一个带指标的 FastAPI 应用：
  GET /hello  快速成功请求
  GET /slow   随机延迟 50~600ms 的请求（制造真实的延迟分布）
  GET /error  固定返回 500（制造错误率）
  GET /metrics Prometheus 抓取端点

启动: .venv/bin/uvicorn app:app --port 8000
"""

import asyncio
import random
import time

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Histogram,
    generate_latest,
)

# 自定义 registry：避免和 prometheus_client 的全局默认表互相污染
registry = CollectorRegistry()

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
    registry=registry,
)

LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["path"],
    registry=registry,
)

app = FastAPI(title="Monitoring Demo")


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start

    path = request.url.path
    if path != "/metrics":  # 不统计抓取本身，避免污染业务指标
        REQUESTS.labels(
            method=request.method,
            path=path,
            status=str(response.status_code),
        ).inc()
        LATENCY.labels(path=path).observe(elapsed)
    return response


@app.get("/hello")
def hello():
    return {"msg": "hello"}


@app.get("/slow")
async def slow():
    await asyncio.sleep(random.uniform(0.05, 0.6))
    return {"msg": "slow response"}


@app.get("/error")
def error():
    raise HTTPException(status_code=500, detail="boom")


@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(registry),
        media_type=CONTENT_TYPE_LATEST,
    )
