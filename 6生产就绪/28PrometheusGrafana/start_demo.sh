#!/usr/bin/env bash
# 启动 28 演示栈：FastAPI + Prometheus + Grafana + 流量生成器
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT="$(cd "$ROOT/../.." && pwd)"
PY="$PROJECT/.venv/bin/python"
UVICORN="$PROJECT/.venv/bin/uvicorn"
PROM_BIN=$(ls -d "$HOME"/.local/opt/monitoring/prometheus-*/prometheus | head -1)
GRAFANA_HOME=$(ls -d "$HOME"/.local/opt/monitoring/grafana-* | head -1)

for port in 8000 9090 3000; do
  if ss -ltn 2>/dev/null | grep -q ":$port "; then
    echo "❌ 端口 $port 已被占用，先执行 ./stop_demo.sh 或检查占用进程"
    exit 1
  fi
done

# 演示数据每次重建，避免旧 TSDB 让就绪判断误读上一轮的数据
rm -rf /tmp/prometheus28-data
mkdir -p /tmp/prometheus28-data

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
GF_DASHBOARDS_PATH="$ROOT/grafana-provisioning/dashboards" \
GF_SERVER_HTTP_ADDR=127.0.0.1 \
GF_SERVER_HTTP_PORT=3000 \
GF_AUTH_ANONYMOUS_ENABLED=true \
GF_AUTH_ANONYMOUS_ORG_ROLE=Viewer \
GF_SECURITY_ADMIN_PASSWORD=admin \
nohup "$GRAFANA_HOME/bin/grafana" server --homepath "$GRAFANA_HOME" \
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
