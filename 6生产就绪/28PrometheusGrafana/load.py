"""
28 演示用的流量生成器

按比例请求三个接口，让 Grafana 面板上有真实曲线：
  70%  /hello  快速成功
  25%  /slow   慢请求（制造 P95 分布）
   5%  /error  500（制造错误率）

用法:
  .venv/bin/python load.py              # 一直跑到 Ctrl+C
  .venv/bin/python load.py --duration 120
"""

import argparse
import http.client
import random
import time
import urllib.request

BASE = "http://127.0.0.1:8000"


def hit(path: str) -> None:
    try:
        with urllib.request.urlopen(BASE + path, timeout=3) as resp:
            resp.read()
    except (OSError, http.client.HTTPException):
        # 连接被重置 / 超时 / 拒绝：演示用，忽略继续打流量
        pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=int, default=0, help="秒；0 表示一直跑")
    parser.add_argument("--interval", type=float, default=0.2, help="两次请求间隔（秒）")
    args = parser.parse_args()

    start = time.time()
    counts = {"hello": 0, "slow": 0, "error": 0}

    while args.duration == 0 or time.time() - start < args.duration:
        roll = random.random()
        if roll < 0.70:
            path, name = "/hello", "hello"
        elif roll < 0.95:
            path, name = "/slow", "slow"
        else:
            path, name = "/error", "error"

        hit(path)
        counts[name] += 1
        time.sleep(args.interval)

    print("本次流量:", counts)


if __name__ == "__main__":
    main()
