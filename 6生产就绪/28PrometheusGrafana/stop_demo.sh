#!/usr/bin/env bash
# 停止 28 演示栈
for name in app28 prom28 grafana28 load28; do
  if [ -f "/tmp/$name.pid" ]; then
    pid=$(cat "/tmp/$name.pid")
    kill "$pid" 2>/dev/null || true
    rm -f "/tmp/$name.pid"
  fi
done
echo "✅ 已停止演示栈"
