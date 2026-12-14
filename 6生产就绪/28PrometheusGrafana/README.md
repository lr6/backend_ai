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
| `start_demo_mac.sh` | **macOS 一键启动**（Homebrew 版 Prometheus + Grafana） |
| `start_demo.sh` | WSL/Linux 一键启动（官方独立二进制） |
| `stop_demo.sh` | 停止演示栈（两个平台通用） |

## 环境

两套启动脚本，按平台选一个：

### macOS（当前这台）

```bash
brew install prometheus grafana
.venv/bin/pip install prometheus-client

./start_demo_mac.sh
.venv/bin/python check.py --wait 60
```

- 二进制路径由 `brew --prefix prometheus/grafana` 动态解析，不写死
- 端口检查用 `lsof`（macOS 没有 Linux 的 `ss`）
- Grafana 仪表盘目录通过 `GF_DASHBOARDS_PATH` 环境变量传入，不再写死绝对路径

### WSL / Linux（2026-12-11 首次学习时的环境）

使用官方独立二进制，无 Docker：

- `~/.local/opt/monitoring/prometheus-<version>.linux-amd64/`
- `~/.local/opt/monitoring/grafana-<version>/`

```bash
./start_demo.sh
.venv/bin/python check.py --wait 60
```

## 启动

两个平台的脚本做的是同一件事：启动 app + Prometheus + Grafana + 流量生成器，PID 写入 `/tmp/*28.pid`。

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
