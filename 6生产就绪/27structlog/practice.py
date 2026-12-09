"""
第六阶段 · 27 structlog — 检验练习

每个函数的 TODO 需要你来实现。
写完后运行: python practice.py
全部通过 = 27 structlog 过关 ✅

练习顺序：
  1. bind 返回新 logger（上下文不互相污染）
  2. 日志级别过滤（make_filtering_bound_logger）
  3. 处理器 processor（改写 event_dict，顺手脱敏）
  4. bound_contextvars（请求级上下文）
  5. log.exception（异常日志）
  6. JSONRenderer（渲染只是链子最后一环）
"""

import contextlib
import io
import json
import logging

import structlog


# ===== 练习 1：bind 返回新 logger =====
def scoped_logger(base, **fields):
    """
    给 base 绑定 fields，返回一个新 logger；base 本身不能被修改。

    例如:
        log   = structlog.get_logger()
        a     = scoped_logger(log, user_id=42)
        b     = scoped_logger(a, list_id=7)

        a 打日志 → 只有 user_id=42
        b 打日志 → user_id=42 和 list_id=7 都有
        log 打日志 → 什么字段都没有
    """
    # TODO
    return base.bind(**fields)


# ===== 练习 2：日志级别过滤 =====
def levels_logged(min_level):
    """
    配置 structlog，只输出 min_level 及以上级别的日志，
    然后依次打四条：debug_msg / info_msg / warning_msg / error_msg，
    返回控制台捕获到的全部文本。

    例如:
        levels_logged("warning") 的返回值里有 "warning_msg"、"error_msg"
        但没有 "debug_msg"、"info_msg"
        levels_logged("debug")   则四条都有

    提示:
        - 级别字符串转 logging 常量: getattr(logging, min_level.upper())
        - 过滤靠 structlog.make_filtering_bound_logger(...) 作为 wrapper_class
        - 先 structlog.reset_defaults()，避免受别的测试影响
        - 想让输出被捕获，logger 必须在 redirect_stdout 的 with 块里创建
        - 渲染器用 structlog.dev.ConsoleRenderer()
    """
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        structlog.reset_defaults()
        structlog.configure(
            processors=[
                structlog.processors.add_log_level,
                structlog.dev.ConsoleRenderer(),
            ],
            wrapper_class=structlog.make_filtering_bound_logger(
                getattr(logging, min_level.upper())
            ),
        )
        log = structlog.get_logger()
        log.debug("debug_msg")
        log.info("info_msg")
        log.warning("warning_msg")
        log.error("error_msg")
    return buf.getvalue()


# ===== 练习 3：处理器 processor =====
def redact(logger, method_name, event_dict):
    """
    一个 structlog processor：把 event_dict 里敏感的 password / token 字段去掉，
    返回一个新的 dict（不要修改传进来的 event_dict）。

    例如:
        redact(None, "info", {"event": "login_failed", "password": "hunter2", "user_id": 42})
        → {"event": "login_failed", "user_id": 42}

        redact(None, "info", {"event": "refresh", "token": "xxx"})
        → {"event": "refresh"}
    """
    # TODO
    return {
        key: value
        for key, value in event_dict.items()
        if key not in ("password", "token")
    }


# ===== 练习 4：bound_contextvars 请求级上下文 =====
def request_scope(log):
    """
    用 structlog.contextvars.bound_contextvars 绑定 request_id="r1"、user_id=42，
    按顺序打这些日志：
        inner_1
        调用一个内层函数，它打 nested
        inner_2
    退出 with 之后再打一条 outer。

    with 块内的三条日志应该自动带上 request_id 和 user_id；
    with 块外的 outer 不能带（上下文必须被清理掉）。
    """
    # TODO
    with structlog.contextvars.bound_contextvars(request_id="r1", user_id=42):
        log.info("inner_1")

        def inner():
            log.info("nested")

        inner()
        log.info("inner_2")
    log.info("outer")


# ===== 练习 5：log.exception =====
def safe_divide(a, b, log):
    """
    安全除法：
        - 成功: 打一条 info 日志 "divide_ok"（带上 a、b、result），返回 result
        - 除零: 打一条 exception 日志 "divide_failed"（带上 a、b），返回 None

    异常日志必须能被 format_exc_info 渲染出 traceback，
    也就是条目里要有 "exception" 字段，且包含异常类名 ZeroDivisionError。
    """
    try:
        result = a / b
    except ZeroDivisionError:
        log.exception("divide_failed", a=a, b=b)
        return None
    log.info("divide_ok", a=a, b=b, result=result)
    return result
    



# ===== 练习 6：JSONRenderer =====
def render_json(fields):
    """
    用 structlog.processors.JSONRenderer 把 fields 渲染成一行 JSON 字符串。

    例如:
        render_json({"event": "todo_created", "user_id": 42})
        → '{"event": "todo_created", "user_id": 42}'  （键顺序不固定）

    提示: 渲染器就是一个 processor，签名同样是 (logger, method_name, event_dict)。
    """
    # TODO
    renderer = structlog.processors.JSONRenderer()
    return renderer(None, "info", dict(fields))


# ============================================
# 测试代码，不要修改下面内容
# ============================================
if __name__ == "__main__":
    errors = []

    def check(label, condition, expected, actual):
        if not condition:
            errors.append(f"{label}: 期望 {expected!r}，实际 {actual!r}")

    def collect_to(bucket):
        """把每条日志的 event_dict 存进 bucket，然后停止后续渲染。"""

        def collect(logger, method_name, event_dict):
            bucket.append(dict(event_dict))
            raise structlog.DropEvent

        return collect

    def fresh():
        """每个测试前重置全局配置，返回 (收集桶, logger)。"""
        structlog.reset_defaults()
        bucket = []
        structlog.configure(
            processors=[
                structlog.contextvars.merge_contextvars,
                structlog.processors.add_log_level,
                structlog.processors.format_exc_info,
                collect_to(bucket),
            ],
            wrapper_class=structlog.make_filtering_bound_logger(logging.DEBUG),
        )
        return bucket, structlog.get_logger()

    # ---- 练习 1 ----
    try:
        bucket, log = fresh()
        a = scoped_logger(log, user_id=42)
        b = scoped_logger(a, list_id=7)
        a.info("a_event")
        b.info("b_event")
        log.info("base_event")
        events = [e.get("event") for e in bucket]
        check("练习1 日志条数", len(bucket) == 3, 3, len(bucket))
        if len(bucket) >= 3:
            check("练习1 a 的字段", bucket[0].get("user_id") == 42, 42, bucket[0].get("user_id"))
            check("练习1 a 不应有 list_id", "list_id" not in bucket[0], "无 list_id", bucket[0].get("list_id"))
            check("练习1 b 继承 user_id", bucket[1].get("user_id") == 42, 42, bucket[1].get("user_id"))
            check("练习1 b 有 list_id", bucket[1].get("list_id") == 7, 7, bucket[1].get("list_id"))
            check("练习1 base 不应有 user_id", "user_id" not in bucket[2], "无 user_id", bucket[2].get("user_id"))
            check("练习1 日志顺序", events == ["a_event", "b_event", "base_event"], ["a_event", "b_event", "base_event"], events)
    except Exception as e:
        errors.append(f"练习1 崩溃: {e!r}")

    # ---- 练习 2 ----
    try:
        out_warn = levels_logged("warning")
        check("练习2 warning 级保留 warning_msg", "warning_msg" in out_warn, "包含", out_warn)
        check("练习2 warning 级保留 error_msg", "error_msg" in out_warn, "包含", out_warn)
        check("练习2 warning 级丢弃 debug_msg", "debug_msg" not in out_warn, "不包含", out_warn)
        check("练习2 warning 级丢弃 info_msg", "info_msg" not in out_warn, "不包含", out_warn)

        out_info = levels_logged("info")
        check("练习2 info 级保留 info_msg", "info_msg" in out_info, "包含", out_info)
        check("练习2 info 级丢弃 debug_msg", "debug_msg" not in out_info, "不包含", out_info)
    except Exception as e:
        errors.append(f"练习2 崩溃: {e!r}")

    # ---- 练习 3 ----
    try:
        src = {"event": "login_failed", "password": "hunter2", "user_id": 42}
        out = redact(None, "info", src)
        check("练习3 password 被去掉", "password" not in out, "无 password", out)
        check("练习3 保留 event", out.get("event") == "login_failed", "login_failed", out.get("event"))
        check("练习3 保留 user_id", out.get("user_id") == 42, 42, out.get("user_id"))
        check("练习3 不修改入参", src.get("password") == "hunter2", "hunter2", src.get("password"))

        out2 = redact(None, "info", {"event": "refresh", "token": "xxx"})
        check("练习3 token 被去掉", "token" not in out2, "无 token", out2)
        check("练习3 单字段也保留 event", out2.get("event") == "refresh", "refresh", out2.get("event"))
    except Exception as e:
        errors.append(f"练习3 崩溃: {e!r}")

    # ---- 练习 4 ----
    try:
        bucket, log = fresh()
        request_scope(log)
        events = [e.get("event") for e in bucket]
        check("练习4 日志顺序", events == ["inner_1", "nested", "inner_2", "outer"], ["inner_1", "nested", "inner_2", "outer"], events)
        if len(bucket) == 4:
            for i in range(3):
                check(f"练习4 第{i + 1}条带 request_id", bucket[i].get("request_id") == "r1", "r1", bucket[i].get("request_id"))
                check(f"练习4 第{i + 1}条带 user_id", bucket[i].get("user_id") == 42, 42, bucket[i].get("user_id"))
            check("练习4 outer 无 request_id", "request_id" not in bucket[3], "无 request_id", bucket[3].get("request_id"))
            check("练习4 outer 无 user_id", "user_id" not in bucket[3], "无 user_id", bucket[3].get("user_id"))
    except Exception as e:
        errors.append(f"练习4 崩溃: {e!r}")

    # ---- 练习 5 ----
    try:
        bucket, log = fresh()
        r = safe_divide(1, 0, log)
        check("练习5 除零返回 None", r is None, None, r)
        last = bucket[-1] if bucket else {}
        check("练习5 异常日志 event", last.get("event") == "divide_failed", "divide_failed", last.get("event"))
        check("练习5 异常日志 level", last.get("level") == "error", "error", last.get("level"))
        check("练习5 异常日志带 a", last.get("a") == 1, 1, last.get("a"))
        check("练习5 异常日志带 b", last.get("b") == 0, 0, last.get("b"))
        check("练习5 有 traceback", "ZeroDivisionError" in str(last.get("exception", "")), "包含 ZeroDivisionError", last.get("exception"))

        bucket2, log2 = fresh()
        r2 = safe_divide(10, 2, log2)
        check("练习5 正常除法结果", r2 == 5.0, 5.0, r2)
        last2 = bucket2[-1] if bucket2 else {}
        check("练习5 正常日志 event", last2.get("event") == "divide_ok", "divide_ok", last2.get("event"))
        check("练习5 正常日志无 exception", "exception" not in last2, "无 exception", last2.get("exception"))
    except Exception as e:
        errors.append(f"练习5 崩溃: {e!r}")

    # ---- 练习 6 ----
    try:
        fields = {"event": "todo_created", "user_id": 42}
        out = render_json(fields)
        check("练习6 返回字符串", isinstance(out, str), "str", type(out))
        parsed = json.loads(out) if isinstance(out, str) else None
        check("练习6 JSON 可解析且内容一致", parsed == fields, fields, parsed)
    except Exception as e:
        errors.append(f"练习6 崩溃: {e!r}")

    # ---- 汇总 ----
    structlog.reset_defaults()
    if errors:
        print(f"有 {len(errors)} 个测试没通过：")
        for e in errors:
            print("  " + e)
    else:
        print("🎉 全部通过！27 structlog = ✅")
