"""
27 structlog — 集成验证脚本

运行: python check.py
全部通过 = FastAPI 里的结构化日志接好了 ✅
"""

import contextlib
import io
import json
import re

import structlog
from fastapi.testclient import TestClient

import app as app_module


def main():
    errors = []
    checks = 0

    def check(label, condition, expected, actual):
        nonlocal checks
        checks += 1
        if not condition:
            errors.append(f"{label}: 期望 {expected!r}，实际 {actual!r}")

    buf = io.StringIO()
    client = TestClient(app_module.app, raise_server_exceptions=False)

    # 所有请求的日志都接进 buf
    with contextlib.redirect_stdout(buf):
        r1 = client.get("/hello", headers={"x-request-id": "req-1"})
        r2 = client.get("/hello")
        r3 = client.get("/boom", headers={"x-request-id": "req-3"})
        structlog.get_logger().info("outside_request")

    lines = [line for line in buf.getvalue().splitlines() if line.strip()]

    # ---- 1. 每行都是合法 JSON ----
    entries = []
    for line in lines:
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            errors.append(f"日志行不是合法 JSON: {line!r}")

    # ---- 2. 公共字段 ----
    for entry in entries:
        for key in ("event", "level", "timestamp"):
            if key not in entry:
                errors.append(f"日志缺少字段 {key}: {entry!r}")

    by_event = {}
    for entry in entries:
        by_event.setdefault(entry.get("event"), []).append(entry)

    # ---- 3. 响应与 header ----
    check("r1 状态码", r1.status_code == 200, 200, r1.status_code)
    check("r1 响应体", r1.json() == {"ok": True}, {"ok": True}, r1.json())
    check("r1 回显 request_id", r1.headers.get("x-request-id") == "req-1", "req-1", r1.headers.get("x-request-id"))

    rid2 = r2.headers.get("x-request-id")
    check("r2 生成了 request_id", rid2 is not None, "非空", rid2)
    check("r2 request_id 是 12 位十六进制", bool(re.fullmatch(r"[0-9a-f]{12}", rid2 or "")), "12 位 hex", rid2)
    check("r2 不复用上一个请求的 id", rid2 != "req-1", "不等于 req-1", rid2)

    # ---- 4. 请求 1 的日志 ----
    req1 = [e for e in entries if e.get("request_id") == "req-1"]
    check("req-1 有 2 条日志", len(req1) == 2, 2, len(req1))
    if len(req1) == 2:
        hello1, finished1 = req1
        check("req-1 hello 事件名", hello1.get("event") == "hello", "hello", hello1.get("event"))
        check("req-1 hello 带 user_id", hello1.get("user_id") == 42, 42, hello1.get("user_id"))
        check("req-1 hello 带 path", hello1.get("path") == "/hello", "/hello", hello1.get("path"))
        check("req-1 完成事件", finished1.get("event") == "request_finished", "request_finished", finished1.get("event"))
        check("req-1 状态码", finished1.get("status") == 200, 200, finished1.get("status"))
        check("req-1 耗时", isinstance(finished1.get("duration_ms"), (int, float)), "数字", finished1.get("duration_ms"))

    # ---- 5. 请求 2 的日志（自动生成 id） ----
    req2 = [e for e in entries if e.get("request_id") == rid2]
    check("req-2 有 2 条日志", len(req2) == 2, 2, len(req2))
    check("req-2 事件顺序", [e.get("event") for e in req2] == ["hello", "request_finished"], ["hello", "request_finished"], [e.get("event") for e in req2])
    check("req-2 不串 req-1 的字段", all(e.get("request_id") == rid2 for e in req2), rid2, [e.get("request_id") for e in req2])

    # ---- 6. 异常请求 ----
    check("r3 状态码 500", r3.status_code == 500, 500, r3.status_code)
    failed = by_event.get("request_failed", [])
    check("有 request_failed 日志", len(failed) == 1, 1, len(failed))
    if failed:
        f = failed[0]
        check("失败日志 request_id", f.get("request_id") == "req-3", "req-3", f.get("request_id"))
        check("失败日志 path", f.get("path") == "/boom", "/boom", f.get("path"))
        check("失败日志 level", f.get("level") == "error", "error", f.get("level"))
        check("失败日志带 traceback", "ZeroDivisionError" in str(f.get("exception", "")), "包含 ZeroDivisionError", f.get("exception"))
    check("异常请求没有 request_finished", not any(e.get("request_id") == "req-3" and e.get("event") == "request_finished" for e in entries), "无", "有")

    # ---- 7. 请求外日志不带上下文 ----
    outside = by_event.get("outside_request", [])
    check("outside 日志存在", len(outside) == 1, 1, len(outside))
    if outside:
        check("outside 无 request_id", "request_id" not in outside[0], "无 request_id", outside[0].get("request_id"))
        check("outside 无 path", "path" not in outside[0], "无 path", outside[0].get("path"))

    # ---- 汇总 ----
    if errors:
        print(f"有 {len(errors)} 项没通过（共 {checks} 项）：")
        for e in errors:
            print("  " + e)
    else:
        print(f"🎉 {checks} 项全部通过！FastAPI 结构化日志集成 = ✅")


if __name__ == "__main__":
    main()
