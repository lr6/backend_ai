"""第六阶段 · 31 Kubernetes — 用只读 Todo 示例观察请求落在哪个副本。"""

import socket

from fastapi import FastAPI

app = FastAPI(title="Todo API", version="v1")


@app.get("/todos")
def list_todos():
    """返回固定的示例数据、应用版本和处理请求的主机名。"""
    return {
        "hostname": socket.gethostname(),
        "version": app.version,
        "items": [{"id": 1, "title": "学习 Kubernetes"}],
    }
