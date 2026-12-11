"""
第六阶段 · 28 Prometheus + Grafana — 检验练习

每个函数的 TODO 需要你来实现。
写完后运行: .venv/bin/python 6生产就绪/28PrometheusGrafana/practice.py
全部通过 = 28 过关 ✅

提示: 本章用 prometheus_client 库，已装进项目 .venv。
"""

from fastapi import FastAPI, Request, Response
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)


# ===== 练习 1：Counter（只增不减）=====
def count_requests(registry: CollectorRegistry) -> Counter:
    """
    创建一个名为 http_requests_total 的 Counter，带 method / status 两个 label，
    并模拟 3 次请求：
        GET  /  200  两次
        POST /  201  一次

    返回这个 Counter 对象（测试会用它所在的 registry 导出文本）。

    预期导出（节选）:
        http_requests_total{method="GET",status="200"} 2.0
        http_requests_total{method="POST",status="201"} 1.0
    """
    counter = Counter(
        "http_requests_total",
        "Total HTTP requests",
        ["method", "status"],
        registry=registry,
    )
    counter.labels(method="GET", status="200").inc()   # 第 1 次 GET 200
    counter.labels(method="GET", status="200").inc()   # 第 2 次 GET 200
    counter.labels(method="POST", status="201").inc()  # 1 次 POST 201
    return counter


# ===== 练习 2：Gauge（可增可减）=====
def track_connections(
    registry: CollectorRegistry, room: str, connect: int, disconnect: int
) -> Gauge:
    """
    创建一个名为 active_ws_connections 的 Gauge，带 room label，
    然后：
        connect 次 .inc()
        disconnect 次 .dec()

    例如: track_connections(r, "room-a", connect=5, disconnect=2)
         → 导出 active_ws_connections{room="room-a"} 3.0
    """
    gauge = Gauge(
        "active_ws_connections",
        "Current WebSocket connections",
        ["room"],
        registry=registry,
    )
    child = gauge.labels(room=room)
    for _ in range(connect):
        child.inc()
    for _ in range(disconnect):
        child.dec()
    return gauge


# ===== 练习 3：Histogram（分桶统计分布）=====
def observe_durations(registry: CollectorRegistry, durations: list) -> Histogram:
    """
    创建一个名为 http_request_duration_seconds 的 Histogram，
    对 durations 里每个值调用 .observe()。

    例如: observe_durations(r, [0.05, 0.2, 0.8])
         → _count 3.0、_sum 1.05
         → _bucket{le="0.05"} 1.0（≤0.05 的有 1 个）
         → _bucket{le="0.25"} 2.0（≤0.25 的有 2 个）
         → _bucket{le="+Inf"}  3.0（全部）
    """
    histogram = Histogram(
        "http_request_duration_seconds",   # 名字照抄
        "Request duration",                # HELP 随便写
        registry=registry,                 # 登记到传入的表
    )
    for d in durations:
        histogram.observe(d)
    return histogram


# ===== 练习 4：解析 Prometheus 文本格式 =====
def parse_exposition(text: str) -> dict:
    """
    解析 /metrics 返回的文本，返回 {序列名: 值}。

    - 以 # 开头的行是 HELP/TYPE 注释，跳过
    - 空行跳过
    - 正常行格式: <指标名{labels}> <数值>
      用 rsplit(" ", 1) 从右边切一刀，左边是序列名、右边是值（float）

    例如:
        text = '''# HELP x
        http_requests_total{method="GET",status="200"} 2.0
        active_ws_connections{room="42"} 7.0
        '''
        parse_exposition(text) == {
            'http_requests_total{method="GET",status="200"}': 2.0,
            'active_ws_connections{room="42"}': 7.0,
        }
    """
    result = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        series, value = line.rsplit(" ", 1)
        result[series] = float(value)
    return result


# ===== 练习 5：rate() 的语义 =====
def counter_rate(prev_value: float, curr_value: float, elapsed_seconds: float) -> float:
    """
    计算 Counter 的每秒增长速率 = 增长量 / 时间间隔（秒）。

    关键：Counter 在进程重启后会归零，所以如果 curr_value < prev_value，
    说明中间重启过，增长量按 curr_value 算（相当于从 0 重新开始）。

    例如:
        counter_rate(100, 160, 60) -> 1.0      # 60 秒涨了 60
        counter_rate(100, 20, 60)  -> 0.3333   # 重启过，涨了 20
    """
    if curr_value >= prev_value:
        increase = curr_value - prev_value
    else:
        increase = curr_value
    return increase / elapsed_seconds


# ===== 练习 6：从 Histogram 桶估算 P95 =====
def histogram_p95(buckets: list) -> float:
    """
    buckets 是 [(le, 累计计数), ...]，按 le 升序，最后一项 le 为 inf。
    返回「累计计数首次达到 95% 总请求数」的那个桶的上界 le。

    这是 histogram_quantile 的简化版（Prometheus 真实实现还会在桶内插值）。

    例如:
        [(0.1, 50), (0.5, 90), (1.0, 99), (float("inf"), 100)]
        总数 100，95% = 95 → 第一个 ≥95 的桶是 (1.0, 99) → 返回 1.0
    """
    total = buckets[-1][1]
    target = total * 0.95
    for le, count in buckets:
        if count >= target:
            return le


# ===== 练习 7：FastAPI 集成 =====
def create_app():
    """
    创建并返回一个 FastAPI app，包含：

    1. 一个自定义 CollectorRegistry（不要用默认全局 registry，
       否则重复创建 app 会报 Duplicated timeseries）
    2. Counter http_requests_total，labels 为 method / path / status
    3. @app.middleware("http") 中间件：每个请求完成后（call_next 之后）
       对 method / url.path / 响应状态码 计数
    4. GET /hello 返回 {"msg": "hello"}，用于测试
    5. GET /metrics 返回 generate_latest(registry)，Content-Type 用
       prometheus_client.CONTENT_TYPE_LATEST

    验收（TestClient 调两次 /hello 后看 /metrics）:
        http_requests_total{method="GET",path="/hello",status="200"} 2.0
    """
    registry = CollectorRegistry()
    counter = Counter(
        "http_requests_total",
        "Total HTTP requests",
        ["method", "path", "status"],   # 比练习 1 多一个 path
        registry=registry,
    )
    app = FastAPI()

    @app.middleware("http")
    async def track_requests(request: Request, call_next):
        response = await call_next(request)  # 先让请求走完，拿到响应
        counter.labels(
            method=request.method,
            path=request.url.path,
            status=str(response.status_code),
        ).inc()
        return response

    @app.get("/hello")
    def hello():
        return {"msg": "hello"}

    @app.get("/metrics")
    def metrics():
        return Response(
            content=generate_latest(registry),
            media_type=CONTENT_TYPE_LATEST,
        )

    return app


# ============================================
# 测试代码，不要修改下面内容
# ============================================
if __name__ == "__main__":
    import math
    import warnings

    warnings.filterwarnings(
        "ignore", message="Using `httpx` with `starlette.testclient` is deprecated.*"
    )

    errors = []

    def check(name, ok, expected, actual):
        if not ok:
            errors.append(f"{name} — 期望 {expected!r}, 实际 {actual!r}")

    def parse(text):
        """测试专用的解析器（和练习 4 独立，避免连锁失败）"""
        result = {}
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            series, value = line.rsplit(" ", 1)
            result[series] = float(value)
        return result

    # ---------- 练习 1 ----------
    try:
        r1 = CollectorRegistry()
        count_requests(r1)
        s = parse(generate_latest(r1).decode())
        check(
            "练习1 GET 200",
            s.get('http_requests_total{method="GET",status="200"}') == 2.0,
            'http_requests_total{method="GET",status="200"} = 2.0',
            s.get('http_requests_total{method="GET",status="200"}'),
        )
        check(
            "练习1 POST 201",
            s.get('http_requests_total{method="POST",status="201"}') == 1.0,
            'http_requests_total{method="POST",status="201"} = 1.0',
            s.get('http_requests_total{method="POST",status="201"}'),
        )
    except Exception as e:
        errors.append(f"练习1 运行异常: {type(e).__name__}: {e}")

    # ---------- 练习 2 ----------
    try:
        r2 = CollectorRegistry()
        track_connections(r2, "room-a", connect=5, disconnect=2)
        s = parse(generate_latest(r2).decode())
        check(
            "练习2 Gauge 5-2=3",
            s.get('active_ws_connections{room="room-a"}') == 3.0,
            'active_ws_connections{room="room-a"} = 3.0',
            s.get('active_ws_connections{room="room-a"}'),
        )
    except Exception as e:
        errors.append(f"练习2 运行异常: {type(e).__name__}: {e}")

    # ---------- 练习 3 ----------
    try:
        r3 = CollectorRegistry()
        observe_durations(r3, [0.05, 0.2, 0.8])
        s = parse(generate_latest(r3).decode())
        check(
            "练习3 count=3",
            s.get("http_request_duration_seconds_count") == 3.0,
            "http_request_duration_seconds_count = 3.0",
            s.get("http_request_duration_seconds_count"),
        )
        check(
            "练习3 sum≈1.05",
            s.get("http_request_duration_seconds_sum") is not None
            and math.isclose(s["http_request_duration_seconds_sum"], 1.05, rel_tol=1e-6),
            "http_request_duration_seconds_sum ≈ 1.05",
            s.get("http_request_duration_seconds_sum"),
        )
        check(
            "练习3 桶 le=0.05",
            s.get('http_request_duration_seconds_bucket{le="0.05"}') == 1.0,
            'le="0.05" -> 1.0',
            s.get('http_request_duration_seconds_bucket{le="0.05"}'),
        )
        check(
            "练习3 桶 le=0.25",
            s.get('http_request_duration_seconds_bucket{le="0.25"}') == 2.0,
            'le="0.25" -> 2.0',
            s.get('http_request_duration_seconds_bucket{le="0.25"}'),
        )
        check(
            "练习3 桶 +Inf",
            s.get('http_request_duration_seconds_bucket{le="+Inf"}') == 3.0,
            'le="+Inf" -> 3.0',
            s.get('http_request_duration_seconds_bucket{le="+Inf"}'),
        )
    except Exception as e:
        errors.append(f"练习3 运行异常: {type(e).__name__}: {e}")

    # ---------- 练习 4 ----------
    try:
        sample = (
            "# HELP x\n"
            'http_requests_total{method="GET",status="200"} 2.0\n'
            'active_ws_connections{room="42"} 7.0\n'
            "\n"
            "# TYPE y\n"
        )
        got = parse_exposition(sample)
        expected = {
            'http_requests_total{method="GET",status="200"}': 2.0,
            'active_ws_connections{room="42"}': 7.0,
        }
        check("练习4 解析结果", got == expected, expected, got)
    except Exception as e:
        errors.append(f"练习4 运行异常: {type(e).__name__}: {e}")

    # ---------- 练习 5 ----------
    try:
        check("练习5 正常情况", counter_rate(100, 160, 60) == 1.0, 1.0, counter_rate(100, 160, 60))
        got = counter_rate(100, 20, 60)
        check(
            "练习5 重启归零",
            got is not None and math.isclose(got, 20 / 60, rel_tol=1e-9),
            20 / 60,
            got,
        )
    except Exception as e:
        errors.append(f"练习5 运行异常: {type(e).__name__}: {e}")

    # ---------- 练习 6 ----------
    try:
        inf = float("inf")
        got = histogram_p95([(0.1, 50), (0.5, 90), (1.0, 99), (inf, 100)])
        check("练习6 落在 (1.0, 99)", got == 1.0, 1.0, got)
        got = histogram_p95([(0.1, 10), (0.5, 95), (1.0, 100), (inf, 100)])
        check("练习6 95% 首次达标", got == 0.5, 0.5, got)
    except Exception as e:
        errors.append(f"练习6 运行异常: {type(e).__name__}: {e}")

    # ---------- 练习 7 ----------
    try:
        from fastapi.testclient import TestClient

        app = create_app()
        client = TestClient(app)
        first = client.get("/hello")
        check("练习7 /hello 状态码", first.status_code == 200, 200, first.status_code)
        client.get("/hello")  # 第二次
        resp = client.get("/metrics")
        check(
            "练习7 /metrics content-type",
            resp.headers.get("content-type", "").startswith("text/plain"),
            "text/plain...",
            resp.headers.get("content-type"),
        )
        s = parse(resp.text)
        series = 'http_requests_total{method="GET",path="/hello",status="200"}'
        check("练习7 /hello 计数=2", s.get(series) == 2.0, f"{series} = 2.0", s.get(series))
    except Exception as e:
        errors.append(f"练习7 运行异常: {type(e).__name__}: {e}")

    # ---------- 汇总 ----------
    if errors:
        print(f"有 {len(errors)} 个测试没通过：")
        for e in errors:
            print("  ❌ " + e)
    else:
        print("🎉 全部通过！28 Prometheus + Grafana = ✅")
