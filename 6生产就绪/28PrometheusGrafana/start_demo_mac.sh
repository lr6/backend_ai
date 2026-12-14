#!/usr/bin/env bash
# 启动 28 演示栈（macOS 版）：FastAPI + Prometheus + Grafana + 流量生成器
#
# 与 start_demo.sh（WSL/Linux 版）的区别：
#   - Prometheus / Grafana 用 Homebrew 安装的二进制，不依赖 ~/.local/opt 里的 Linux 包
#   - 端口检查用 macOS 自带的 lsof，不用 Linux 的 ss
#   - 仪表盘目录用环境变量传，不再写死路径
#
# 前置：brew install prometheus grafana
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT="$(cd "$ROOT/../.." && pwd)"
PY="$PROJECT/.venv/bin/python"
UVICORN="$PROJECT/.venv/bin/uvicorn"

PROM_BIN="$(brew --prefix prometheus 2>/dev/null || true)/bin/prometheus"
GRAFANA_PREFIX="$(brew --prefix grafana 2>/dev/null || true)"
GRAFANA_BIN="$GRAFANA_PREFIX/bin/grafana"
GRAFANA_HOME="$GRAFANA_PREFIX/share/grafana"

if [ ! -x "$PROM_BIN" ]; then
  echo "❌ 缺少 prometheus，先执行: brew install prometheus"
  exit 1
fi
if [ ! -x "$GRAFANA_BIN" ]; then
  echo "❌ 缺少 grafana，先执行: brew install grafana"
  exit 1
fi
if [ ! -x "$UVICORN" ]; then
  echo "❌ 找不到 $UVICORN，先在项目根准备 .venv"
  exit 1
fi
if ! "$PY" -c "import fastapi, uvicorn, prometheus_client" 2>/dev/null; then
  echo "❌ .venv 缺少依赖，先执行: $PROJECT/.venv/bin/pip install prometheus-client"
  exit 1
fi

for port in 8000 9090 3000; do
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "❌ 端口 $port 已被占用，先执行 ./stop_demo.sh 或检查占用进程"
    exit 1
  fi
done

# 演示数据每次重建：复用旧 TSDB 会让重启后的查询立刻返回上一轮数据，
# 就绪判断和面板都会被「历史残留」误导。
rm -rf /tmp/prometheus28-data
mkdir -p /tmp/prometheus28-data /tmp/grafana28-data

nohup "$UVICORN" app:app --host 127.0.0.1 --port 8000 --app-dir "$ROOT" \
  >/tmp/app28.log 2>&1 &
echo $! >/tmp/app28.pid

nohup "$PROM_BIN" \
  --config.file="$ROOT/prometheus.yml" \
  --storage.tsdb.path=/tmp/prometheus28-data \
  --web.listen-address=127.0.0.1:9090 \
  >/tmp/prom28.log 2>&1 &
echo $! >/tmp/prom28.pid

GF_PATHS_PROVISIONING="$ROOT/grafana-provisioning" \
GF_PATHS_DATA=/tmp/grafana28-data \
GF_DASHBOARDS_PATH="$ROOT/grafana-provisioning/dashboards" \
GF_SERVER_HTTP_ADDR=127.0.0.1 \
GF_SERVER_HTTP_PORT=3000 \
GF_AUTH_ANONYMOUS_ENABLED=true \
GF_AUTH_ANONYMOUS_ORG_ROLE=Viewer \
GF_SECURITY_ADMIN_PASSWORD=admin \
nohup "$GRAFANA_BIN" server --homepath "$GRAFANA_HOME" \
  >/tmp/grafana28.log 2>&1 &
echo $! >/tmp/grafana28.pid

nohup "$PY" "$ROOT/load.py" --duration 3600 --interval 0.2 \
  >/tmp/load28.log 2>&1 &
echo $! >/tmp/load28.pid

echo "启动中（PID 已写入 /tmp/*28.pid）"
echo "  App:        http://localhost:8000/hello"
echo "  Prometheus: http://localhost:9090"
echo "  Grafana:    http://localhost:3000  (admin/admin，或匿名查看)"
echo "  自检:       $PY $ROOT/check.py --wait 60"
