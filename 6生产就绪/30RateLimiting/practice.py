"""
第六阶段 · 30 Rate Limiting（限流）— 检验练习

从项目根目录运行
.venv/bin/python 6生产就绪/30RateLimiting/practice.py
练习 1–3 模拟 Redis。练习 4 和 6 共用一台自动启动和关闭的临时 redis-server。
练习 5–6 用 FastAPI 和 slowapi 在进程内发送测试请求。
"""

from fastapi import Request
from slowapi import Limiter


# ===== 练习 1：用 Redis 给短信接口限流 =====
def allow_sms(redis, user_id: int, limit: int, seconds: int) -> bool:
    """
    每个用户从首次请求起计时，窗口内前 limit 次放行，超出就拒绝。
    用 sms:{用户 ID} 作为 key，例如用户 42 对应 "sms:42"。
    redis.incr(key) 给计数加 1 并返回新值，key 不存在时返回 1。
    redis.expire(key, seconds) 从现在起设置过期时间，只在窗口开始时调用。

    例如同一窗口连续调用 allow_sms(redis, 42, 3, 60) 四次
    → True、True、True、False。过期后再调用一次 → True。
    """
    key = f"sms:{user_id}"
    count = redis.incr(key)
    if count == 1:
        redis.expire(key, seconds)

    if count > limit:
        return False
    else:
        return True


# ===== 练习 2：清理滑动窗口，统计还有效的请求 =====
def count_recent(redis, key: str, now: int, seconds: int) -> int:
    """
    ZSet 中每条记录代表一次已放行的请求，score 是请求发生的秒数。
    清理窗口 (now - seconds, now] 之外的旧记录，返回剩余请求数。
    假设没有未来的记录，本题不添加新请求。

    例如 key 中有三条记录，分数分别是 59、60、70。
    count_recent(redis, key, now=120, seconds=60) → 1，只剩分数为 70 的记录。
    """
    redis.zremrangebyscore(key, "-inf", now - seconds)
    return redis.zcard(key)


# ===== 练习 3：滑动窗口限流，只记录放行的请求 =====
def allow_sliding(
    redis, key: str, request_id: str, now: int, limit: int, seconds: int
) -> bool:
    """
    复用 count_recent，判断当前请求能否放行。本题假设请求依次到达。
    窗口内最多放行 limit 次。拒绝时返回 False，不写入新记录。
    放行时用 zadd 记录本次请求并返回 True。唯一的 request_id 由调用方提供。

    例如窗口内已有两次请求，allow_sliding(redis, "sms:42", "c", 59, 3, 60)
    → True，记录成员 "c"，分数为 59。同一秒再来请求 "d" → False。
    """
    # TODO 复用练习 2，检查是否还有额度
    count = count_recent(redis, key, now, seconds)
    # TODO 只有放行时才记录本次请求
    if count < limit:
        redis.zadd(key, {request_id: now})
        return True
    return False


# ===== 练习 4：用一段 Lua 脚本完成滑动窗口限流 =====
def sliding_script() -> str:
    """
    返回 Lua 脚本字符串，测试负责调用 Redis EVAL。只需在三引号内写 Lua。
    KEYS[1] 是限流 key。ARGV[1] 到 ARGV[4] 依次为 now、limit、seconds、request_id。
    窗口为 (now - seconds, now]。放行时记录本次请求并返回 1，拒绝时返回 0。

    例如空窗口中，key 为 sms:42，参数依次为 120、1、60、req_a → 1。
    同一秒再来 req_b → 0，集合中仍只有 req_a。
    """
    return """
        local key = KEYS[1]
        local now = tonumber(ARGV[1])
        local limit = tonumber(ARGV[2])
        local seconds = tonumber(ARGV[3])
        local request_id = ARGV[4]
        redis.call("ZREMRANGEBYSCORE", key, "-inf", now - seconds)
        local count = redis.call("ZCARD", key)

        if count >= limit then
            return 0
        end

        redis.call("ZADD", key, now, request_id)
        redis.call("EXPIRE", key, seconds)
        return 1
    """


# ===== 练习 5：让同一 IP 下的登录用户拥有独立额度 =====
def user_key(request: Request) -> str:
    """
    测试模拟认证成功，已把整数用户 ID 存入 request.state.user_id。
    返回带 user: 前缀的字符串。路径和 HTTP 方法由 slowapi 处理。
    例如 request.state.user_id 为 1001 → "user:1001"。
    """
    user_id = request.state.user_id
    return f"user:{user_id}"


def build_limiter() -> Limiter:
    """
    创建并返回一个使用 user_key 的 slowapi Limiter，保留默认的内存存储。
    例如 build_limiter() → 一个 Limiter 实例，收到请求时才计算用户 key。
    """
    # TODO 把上面的函数交给 Limiter 的 key_func 参数
    return Limiter(key_func=user_key)


# ===== 练习 6：让不同 Worker 共享同一份额度 =====
def build_shared_limiter(redis_uri: str) -> Limiter:
    """
    复用练习 5 的 user_key，返回一个使用指定 Redis 地址的 Limiter。
    测试提供临时 Redis 地址，不需要手动启动服务或写死地址。
    例如 A、B 分别调用 build_shared_limiter(同一个地址)，每分钟限 2 次。
    同一用户依次请求 A、B、A 的同一路由 → 200、200、429。
    """
    # TODO 把计数存到 redis_uri 指向的共享 Redis
    user_key
    return Limiter(
        key_func=user_key,
        storage_uri=redis_uri
    )


# ============================================
# 测试代码，不要修改下面内容
# ============================================
if __name__ == "__main__":
    from unittest.mock import Mock, call

    errors = []
    for label, user_id, limit, seconds, count, expected in [
        ("首次请求", 42, 3, 60, 1, True),
        ("窗口内再次请求", 42, 3, 60, 2, True),
        ("刚好达到上限", 42, 3, 60, 3, True),
        ("超过上限", 42, 3, 60, 4, False),
        ("另一位用户首次请求", 7, 2, 30, 1, True),
        ("自定义上限", 7, 2, 30, 3, False),
    ]:
        client = Mock(spec=["incr", "expire"])
        client.incr.return_value = count
        key = f"sms:{user_id}"
        calls = [call.incr(key)]
        if count == 1:
            calls.append(call.expire(key, seconds))
        try:
            actual = allow_sms(client, user_id, limit, seconds)
        except Exception as exc:
            actual = repr(exc)
        if actual is expected and client.mock_calls == calls:
            print(f"✅ {label}")
        else:
            errors.append(
                f"❌ {label} 期望 {expected}，调用 {calls}，"
                f"实际 {actual!r}，调用 {client.mock_calls}"
            )

    for label, key, now, seconds, boundary, removed, remaining in [
        ("删除 59 和边界上的 60，保留 70", "sms:42", 120, 60, 60, 2, 1),
        ("30 秒窗口，旧记录全部过期", "sms:7", 80, 30, 50, 3, 0),
        ("同一秒的两次请求都在窗口内", "sms:8", 61, 60, 1, 0, 2),
    ]:
        client = Mock(spec=["zremrangebyscore", "zcard"])
        client.zremrangebyscore.return_value = removed
        client.zcard.return_value = remaining
        calls = [call.zremrangebyscore(key, "-inf", boundary), call.zcard(key)]
        try:
            actual = count_recent(client, key, now, seconds)
        except Exception as exc:
            actual = repr(exc)
        if type(actual) is int and actual == remaining and client.mock_calls == calls:
            print(f"✅ {label}")
        else:
            errors.append(
                f"❌ {label} 期望剩余 {remaining}，调用 {calls}，"
                f"实际 {actual!r}，调用 {client.mock_calls}"
            )

    for label, key, request_id, now, limit, seconds, remaining, expected in [
        ("窗口为空", "sms:42", "a", 0, 3, 60, 0, True),
        ("还剩最后一次额度", "sms:42", "c", 59, 3, 60, 2, True),
        ("已达上限，拒绝且不写入", "sms:42", "d", 59, 3, 60, 3, False),
        ("旧记录过期后重新放行", "sms:42", "e", 60, 3, 60, 2, True),
        ("下调上限后已有数量超过上限", "sms:7", "f", 80, 1, 30, 2, False),
    ]:
        client = Mock(spec=["zremrangebyscore", "zcard", "zadd"])
        client.zcard.return_value = remaining
        calls = [call.zremrangebyscore(key, "-inf", now - seconds), call.zcard(key)]
        if expected:
            calls.append(call.zadd(key, {request_id: now}))
        try:
            actual = allow_sliding(client, key, request_id, now, limit, seconds)
        except Exception as exc:
            actual = repr(exc)
        if actual is expected and client.mock_calls == calls:
            print(f"✅ {label}")
        else:
            errors.append(
                f"❌ {label} 期望 {expected}，调用 {calls}，"
                f"实际 {actual!r}，调用 {client.mock_calls}"
            )

    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from slowapi import _rate_limit_exceeded_handler
    from slowapi.errors import RateLimitExceeded

    def worker_app(limiter: Limiter) -> FastAPI:
        """创建独立测试应用。例如 worker_app(limiter) → 带 GET /tasks 的应用。"""
        app = FastAPI()
        app.state.limiter = limiter
        app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

        @app.middleware("http")
        async def login(request: Request, call_next):
            """模拟同一个用户。例如任意请求 → 用户 ID 1001。"""
            request.state.user_id = 1001
            return await call_next(request)

        @app.get("/tasks")
        @limiter.limit("2/minute")
        async def tasks(request: Request):
            """返回任务列表。例如首次 GET /tasks → HTTP 200 和空列表。"""
            return []

        return app

    # 练习 4 和 6 只使用临时 Unix socket，不连接日常开发用的 Redis。
    import subprocess
    import tempfile
    import time

    from redis import Redis

    try:
        with tempfile.TemporaryDirectory(dir="/tmp") as directory:
            socket = f"{directory}/redis.sock"
            with subprocess.Popen(
                ["redis-server", "--port", "0", "--unixsocket", socket,
                 "--dir", directory, "--save", "", "--appendonly", "no",
                 "--loglevel", "warning"],
                stdout=subprocess.DEVNULL,
            ) as server:
                try:
                    with Redis(unix_socket_path=socket, decode_responses=True,
                               socket_timeout=2) as db:
                        from pathlib import Path

                        for _ in range(200):
                            if server.poll() is not None:
                                raise RuntimeError("临时 Redis 启动失败")
                            if Path(socket).is_socket():
                                break
                            time.sleep(0.01)
                        db.ping()
                        script = sliding_script()
                        for label, key, now, limit, seconds, rid, expected, records in [
                            ("首次放行", "sms:42", 120, 2, 60, "a", 1, {"a": 120}),
                            ("同秒两条记录", "sms:42", 120, 2, 60, "b", 1, {"a": 120, "b": 120}),
                            ("满额拒绝且不写入", "sms:42", 179, 2, 60, "c", 0, {"a": 120, "b": 120}),
                            ("独立用户", "sms:7", 179, 1, 30, "d", 1, {"d": 179}),
                            ("边界过期后放行", "sms:42", 180, 2, 60, "e", 1, {"e": 180}),
                            ("自定义窗口", "sms:7", 209, 1, 30, "f", 1, {"f": 209}),
                        ]:
                            result = db.eval(script, 1, key, now, limit, seconds, rid)
                            actual = dict(db.zrange(key, 0, -1, withscores=True))
                            if result == expected and actual == records:
                                print(f"✅ Lua {label}")
                            else:
                                errors.append(
                                    f"❌ Lua {label} 期望返回 {expected}、记录 {records}，"
                                    f"实际返回 {result!r}、记录 {actual}"
                                )
                                # 后续请求依赖本次状态，避免连锁报错。
                                break
                        try:
                            uri = f"redis+unix://{socket}"
                            a, b = build_shared_limiter(uri), build_shared_limiter(uri)
                            if not all(isinstance(item, Limiter) for item in (a, b)):
                                errors.append(f"❌ 练习 6 期望两个 Limiter，实际 {a!r}、{b!r}")
                            elif a is b:
                                errors.append("❌ 练习 6 期望独立 Limiter，实际共用同一个实例")
                            else:
                                with TestClient(worker_app(a)) as first, TestClient(worker_app(b)) as second:
                                    codes = [c.get("/tasks").status_code for c in (first, second, first)]
                                if codes == [200, 200, 429]:
                                    print(f"✅ 两个应用共享额度 A → B → A {codes}")
                                else:
                                    errors.append(f"❌ 练习 6 期望 [200, 200, 429]，实际 {codes}")
                        except Exception as exc:
                            errors.append(f"❌ 练习 6 期望共享额度，实际 {type(exc).__name__} {exc}")
                finally:
                    if server.poll() is None:
                        server.terminate()
                        try:
                            server.wait(timeout=2)
                        except subprocess.TimeoutExpired:
                            server.kill()
    except Exception as exc:
        errors.append(f"❌ 练习 4 期望 Lua 正常执行，实际 {type(exc).__name__} {exc}")

    # 练习 5 由测试模拟已认证用户，同一个客户端在两个账号之间切换。
    for uid, expected_key in [(1001, "user:1001"), (1002, "user:1002")]:
        req = Request({"type": "http", "state": {"user_id": uid}})
        try:
            actual_key = user_key(req)
        except Exception as exc:
            actual_key = repr(exc)
        if actual_key == expected_key:
            print(f"✅ 用户 {uid} 的 key")
        else:
            errors.append(f"❌ 用户 {uid} 期望 {expected_key!r}，实际 {actual_key!r}")

    try:
        limiter = build_limiter()
        if not isinstance(limiter, Limiter):
            errors.append(f"❌ build_limiter 期望 Limiter 实例，实际 {limiter!r}")
        else:
            app = FastAPI()
            app.state.limiter = limiter
            app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

            @app.middleware("http")
            async def simulate_login(request: Request, call_next):
                """模拟认证。例如测试指定用户 1001 → 请求状态中的用户 ID 为 1001。"""
                request.state.user_id = app.state.test_user
                return await call_next(request)

            @app.api_route("/todos", methods=["GET", "POST"])
            @limiter.limit("2/minute", per_method=True)
            async def todos(request: Request):
                """测试路由。例如额度内 GET /todos → HTTP 200。"""
                return {"ok": True}

            with TestClient(app) as http:
                for uid, method, expected_codes in [
                    (1001, "GET", [200, 200, 429]),
                    (1002, "GET", [200, 200, 429]),
                    (1001, "POST", [200, 200, 429]),
                    (1001, "GET", [429]),
                ]:
                    app.state.test_user = uid
                    codes = [http.request(method, "/todos").status_code for _ in expected_codes]
                    if codes == expected_codes:
                        print(f"✅ 用户 {uid} {method} {codes}")
                    else:
                        errors.append(f"❌ 用户 {uid} {method} 期望 {expected_codes}，实际 {codes}")
    except Exception as exc:
        errors.append(f"❌ 练习 5 期望按用户限流，实际 {type(exc).__name__} {exc}")

    if errors:
        print(f"有 {len(errors)} 个测试没通过")
        for error in errors:
            print(error)
    else:
        print("🎉 全部通过！30 Rate Limiting 练习 1–6 ✅")
