# 28 Prometheus + Grafana

## 文件说明

| 文件 | 作用 |
|------|------|
| `practice.py` | 6 类指标的练习与自动测试（18 项断言） |
| `app.py` | 演示服务：Counter + Histogram + `/metrics` |
| `prometheus.yml` | Prometheus 抓取配置（每 2 秒抓一次） |
| `grafana-provisioning/` | Grafana 数据源 + 仪表盘自动配置 |
| `load.py` | 流量生成器（70% 成功 / 25% 慢 / 5% 错误） |
| `check.py` | 端到端检查（Prometheus + PromQL + Grafana，10 项） |
| `start_demo.sh` / `stop_demo.sh` | 一键启停演示栈 |

## 环境

本机没有 Docker（WSL 集成未开启），因此使用官方独立二进制：

- `~/.local/opt/monitoring/prometheus-3.16.0.linux-amd64/`
- `~/.local/opt/monitoring/grafana-v11.5.2/`

## 启动

```bash
./start_demo.sh          # 启动 app + Prometheus + Grafana + 流量
.venv/bin/python check.py --wait 60   # 自检
```

## 访问

| 服务 | 地址 | 说明 |
|------|------|------|
| 应用 | http://localhost:8000/hello | `/slow` 慢请求、`/error` 500、`/metrics` 指标 |
| Prometheus | http://localhost:9090 | `/targets` 看抓取状态，`/graph` 跑 PromQL |
| Grafana | http://localhost:3000 | 匿名可看；管理员 `admin/admin` |

Grafana 里打开 **Dashboards → Todo API 监控**，能看到：

- 服务存活（up）
- QPS（按接口）
- 5xx 错误率
- P95 延迟

## 停止

```bash
./stop_demo.sh
```

> 流量生成器默认跑 3600 秒；想停但保留服务，可 `kill $(cat /tmp/load28.pid)`。
