"""
28 Prometheus + Grafana 端到端检查

前置：app / Prometheus / Grafana 已启动，并且 load.py 正在制造流量。

用法:
  .venv/bin/python check.py            # 直接检查
  .venv/bin/python check.py --wait 60  # 等抓取和流量就绪，最多 60 秒
"""

import argparse
import math
import time

import httpx

PROM = "http://127.0.0.1:9090"
GRAFANA = "http://127.0.0.1:3000"
GRAFANA_AUTH = ("admin", "admin")

errors = []


def check(name: str, ok: bool, detail="") -> None:
    print(("✅" if ok else "❌") + " " + name + ("" if ok else f" — 实际: {detail}"))
    if not ok:
        errors.append(name)


def prom_query(expr: str) -> list:
    resp = httpx.get(f"{PROM}/api/v1/query", params={"query": expr}, timeout=5)
    resp.raise_for_status()
    return resp.json()["data"]["result"]


def scalar(expr: str):
    result = prom_query(expr)
    if not result:
        return None
    return float(result[0]["value"][1])


def target_is_up() -> bool:
    """targets API 里 todo-api 的 health 是否为 up。

    不能用 up 查询判断就绪：如果复用了旧 TSDB，重启后查询会立刻返回
    上一轮的数据；targets 的 health 才是本次进程真实抓取的结果。
    """
    targets = httpx.get(f"{PROM}/api/v1/targets", timeout=5).json()["data"]
    hit = [t for t in targets.get("activeTargets", []) if t["labels"].get("job") == "todo-api"]
    return bool(hit) and hit[0]["health"] == "up"


def wait_ready(seconds: int) -> None:
    deadline = time.time() + seconds
    while time.time() < deadline:
        try:
            qps = scalar("sum(rate(http_requests_total[1m]))")
            err = scalar('sum(rate(http_requests_total{status=~"5.."}[1m]))')
            # 5xx 也要等到有速率：刚启动时可能只发生过 1 次 500，
            # rate() 需要窗口内至少两个采样点，否则会算出 0。
            if target_is_up() and qps is not None and qps > 0 and err is not None and err > 0:
                return
        except Exception:
            pass
        time.sleep(2)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wait", type=int, default=0, help="最多等待多少秒")
    args = parser.parse_args()

    if args.wait:
        print(f"等待抓取和流量就绪（最多 {args.wait}s）…")
        wait_ready(args.wait)

    # ---- Prometheus 侧 ----
    try:
        check("Prometheus /-/healthy", httpx.get(f"{PROM}/-/healthy", timeout=5).status_code == 200)
    except Exception as e:
        check("Prometheus /-/healthy", False, repr(e))

    try:
        up = scalar('up{job="todo-api"}')
        check("up{job=todo-api} == 1", up == 1.0, up)
    except Exception as e:
        check("up{job=todo-api} == 1", False, repr(e))

    try:
        targets = httpx.get(f"{PROM}/api/v1/targets", timeout=5).json()["data"]["activeTargets"]
        hit = [t for t in targets if t["labels"].get("job") == "todo-api"]
        check(
            "target health == up",
            bool(hit) and hit[0]["health"] == "up",
            hit[0]["health"] if hit else "没有 todo-api target",
        )
    except Exception as e:
        check("target health == up", False, repr(e))

    try:
        qps = scalar("sum(rate(http_requests_total[1m]))")
        check("QPS > 0（Counter 在增长）", qps is not None and qps > 0, qps)
    except Exception as e:
        check("QPS > 0（Counter 在增长）", False, repr(e))

    try:
        err = scalar('sum(rate(http_requests_total{status=~"5.."}[1m]))')
        check("5xx 速率 > 0（错误分支被统计）", err is not None and err > 0, err)
    except Exception as e:
        check("5xx 速率 > 0（错误分支被统计）", False, repr(e))

    try:
        count = scalar("sum(http_request_duration_seconds_count)")
        check("延迟样本数 > 0（Histogram 在记录）", count is not None and count > 0, count)
    except Exception as e:
        check("延迟样本数 > 0（Histogram 在记录）", False, repr(e))

    try:
        p95 = scalar(
            "histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[1m])))"
        )
        check(
            "P95 查询有值",
            p95 is not None and not math.isnan(p95) and p95 > 0,
            p95,
        )
    except Exception as e:
        check("P95 查询有值", False, repr(e))

    # ---- Grafana 侧 ----
    try:
        health = httpx.get(f"{GRAFANA}/api/health", timeout=5).json()
        check("Grafana 健康检查", health.get("database") == "ok", health)
    except Exception as e:
        check("Grafana 健康检查", False, repr(e))

    try:
        datasources = httpx.get(
            f"{GRAFANA}/api/datasources", auth=GRAFANA_AUTH, timeout=5
        ).json()
        check("数据源 prom-ds 已加载", any(d.get("uid") == "prom-ds" for d in datasources))
    except Exception as e:
        check("数据源 prom-ds 已加载", False, repr(e))

    try:
        dash = httpx.get(
            f"{GRAFANA}/api/dashboards/uid/todo-api-dash", auth=GRAFANA_AUTH, timeout=5
        ).json()
        title = dash.get("dashboard", {}).get("title")
        check("仪表盘「Todo API 监控」已加载", title == "Todo API 监控", title)
    except Exception as e:
        check("仪表盘「Todo API 监控」已加载", False, repr(e))

    # ---- 汇总 ----
    print()
    if errors:
        print(f"有 {len(errors)} 项没通过：{errors}")
        raise SystemExit(1)
    print("🎉 10 项全绿 — Prometheus 抓取 + PromQL + Grafana 面板全部正常")


if __name__ == "__main__":
    main()
