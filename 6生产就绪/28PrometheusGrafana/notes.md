# 28 Prometheus + Grafana 学习笔记

> 学习日期：2026-12-11
> 目标：知道服务是死是活、快还是慢
> 验证：`practice.py` 18 项断言全绿 + 真实 Prometheus/Grafana 栈 `check.py` 10 项全绿

---

## 一、知识点讲解

### 1. 监控解决什么问题：日志 vs 指标

用户说「网站好慢」时，后端工程师看的是**指标（metrics）**：

- **错误率**飙升 / `up = 0` → 大概率挂了
- **延迟分位数**（P95/P99）升高、错误率正常 → 变慢了
- 再结合 **QPS** 和**资源饱和度**（CPU/内存/连接数）判断是否被流量压垮

**SRE 四大黄金信号：Latency（延迟）、Traffic（流量）、Errors（错误）、Saturation（饱和度）。**

日志和指标互补，不是替代：

| | 日志（structlog） | 指标（metrics） |
|---|---|---|
| 形态 | 一条条事件，带上下文 | 一个个数字，随时间变化 |
| 回答 | 这次请求发生了什么？ | 最近 5 分钟整体怎么样？ |
| 成本 | 多、贵、不适合长期全量存 | 极少、便宜、可存几年 |
| 前端类比 | `console.log` / Sentry 错误记录 | LCP、错误率曲线 |

**为什么不能拿日志统计代替指标（用户第一轮答不出，已讲透）：**

- 日志是「明细」，指标是「汇总」；指标是提前算好的「账本」
- 贵：每条请求一行日志，量大成本爆炸
- 慢：查「最近 5 分钟错误率」要扫几百万行
- 存不久：日志通常几天，指标可以几年

分工：**指标负责整体健康（告警用它），日志负责出问题后定位（告警响了再看）。**

### 2. Metrics 数据模型

Prometheus 的指标就是一个纯文本页面，每行：

```
指标名{label1="值",label2="值"} 数值
http_requests_total{method="GET",status="200"} 1523
```

- **指标名**：这个数字是什么
- **labels**：维度；不同 label 组合 = 不同时间序列
- **值**：当前数字

### 3. 四种指标类型

| 类型 | 特点 | 典型用途 | 前端类比 |
|------|------|---------|---------|
| **Counter** | 只增不减（重启归零） | 请求总数、错误总数 | 页面累计访问量 |
| **Gauge** | 可增可减，当前值 | 在线连接数、内存、队列长度 | 当前在线人数 |
| **Histogram** | 分桶统计分布 | 请求耗时、响应大小 | 前端性能 P95 分布 |
| **Summary** | 客户端算分位数 | 耗时（较少用） | — |

**判断标准：这个数字会不会下降？** 会降就是 Gauge（如活跃 WS 连接数），只涨就是 Counter（如注册用户总数）。

### 4. Prometheus 的抓取模型（pull）

```
你的服务 /metrics  ←── 每 15s 主动拉取 ──  Prometheus  ←── PromQL ──  Grafana
```

`prometheus.yml` 三层：

```yaml
global:
  scrape_interval: 15s
scrape_configs:
  - job_name: "todo-api"
    static_configs:
      - targets: ["localhost:8000"]
```

**`up` 是 Prometheus 自动生成的指标，不需要业务代码：**

- `up{job="todo-api"} = 1` → 抓取成功，服务活着
- `up = 0` → 抓不到（进程崩了 / 端口不通 / 网络问题 / 配置错误）

`up` 是监控系统主动探测的「我能不能看见你」；Counter 是业务上报的「有没有人在用你」。二者要组合看。

### 5. rate() 的语义

Counter 原始值没有直接意义，看的是**增长速度**：

```promql
rate(http_requests_total[5m])   # 最近 5 分钟每秒增长多少
increase(http_requests_total[5m]) # 窗口内总增长量
```

关系：`rate(x[5m]) × 300 ≈ increase(x[5m])`。

**重启归零处理**：如果本次采样 < 上次采样，说明进程重启过，增长量按本次值算（从 0 重新开始）。

```python
if curr >= prev:
    increase = curr - prev
else:
    increase = curr        # 重启过
return increase / elapsed
```

真实 `rate()` 会取窗口内多个采样点，并在多次重启之间逐段累加。

### 6. Histogram 与 P95

Histogram 把耗时分桶，导出三类序列：

```
http_request_duration_seconds_bucket{le="0.05"} 1.0
http_request_duration_seconds_bucket{le="0.25"} 2.0
http_request_duration_seconds_bucket{le="1.0"}  3.0
http_request_duration_seconds_bucket{le="+Inf"} 3.0
http_request_duration_seconds_count 3.0
http_request_duration_seconds_sum   1.05
```

三个要点：

1. `le` = less than or equal（≤），边界值算进去
2. 桶里是**累计计数**（「≤0.25 的一共 2 个」），不是区间计数；单调不减，`+Inf` 恒等于 `_count`
3. 默认桶单位是秒：0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1.0, 2.5, 5.0, 7.5, 10.0, +Inf

P95 简化算法：**从最小桶往右找，第一个累计数 ≥ 95% 总数的桶**，其 `le` 就是 P95 所在区间。真实 `histogram_quantile` 还会在桶内线性插值。

```promql
histogram_quantile(
  0.95,
  sum by (le) (rate(http_request_duration_seconds_bucket[5m]))
)
```

### 7. 常用 PromQL

```promql
up{job="todo-api"}                                # 服务活着吗
sum by (path) (rate(http_requests_total[5m]))     # 每接口 QPS
sum(rate(http_requests_total{status=~"5.."}[5m]))
  / sum(rate(http_requests_total[5m]))            # 5xx 错误率
histogram_quantile(0.95, sum by (le) (...))       # P95 延迟
```

- `sum by (path)`：把不同 method/status 的序列按 path 合并
- `{status=~"5.."}`：label 正则匹配所有 5xx
- `clamp_min(x, 1e-9)`：避免除零

### 8. Grafana 的角色

Grafana 是 **PromQL 的可视化外壳**，本身不存数据：

- **Data Source**：连 Prometheus（一次性配置）
- **Panel**：一条 PromQL + 一种图表（折线/数字卡片/热力图）
- **Dashboard**：多个 Panel 拼成一页
- **Alert**：对面板设阈值（如 5xx 错误率 > 5% 持续 5 分钟 → 通知）

---

## 二、练习 ↔ 知识点映射

| 练习 | 内容 | 对应知识点 |
|------|------|-----------|
| 1 | 创建 Counter + labels | Counter 只增不减、label 维度、registry |
| 2 | 创建 Gauge，inc/dec | Gauge 可增可减（用户第一轮概念错在这） |
| 3 | 创建 Histogram，observe | `_bucket`/`_sum`/`_count`、累计桶 |
| 4 | 解析 `/metrics` 文本 | exposition 格式、`rsplit`、跳过注释 |
| 5 | 实现 `counter_rate` | rate 语义、重启归零 |
| 6 | 从桶估算 P95 | histogram_quantile 原理、`>=` 边界 |
| 7 | FastAPI 集成 | 中间件、`generate_latest`、CONTENT_TYPE_LATEST |

---

## 三、练习纠错全记录

### 探底

- Q1「服务挂了 vs 变慢怎么判断」→ **不知道** → 直接讲四大黄金信号
- Q2「Prometheus / Grafana 是什么」→ **只听过 Grafana，不知道是干什么的** → 从地图讲起

### 概念错题：活跃 WS 连接数用了 Counter

用户答：1 Counter、2 Counter、3 Histogram（2、3 对）。

**现象**：第 1 题「当前活跃的 WebSocket 连接数」答 Counter。

**原因**：只想到「连接数会变多」，没想「连接会断开、数字会变小」。

**纠正**：判断标准只有一条——**会不会下降**。10 个连接断开 3 个只剩 7，Counter 没有 `dec()`，表达不了。Gauge 才能。

**对应知识点**：四种指标类型（Counter / Gauge / Histogram / Summary）。

### 「日志为什么不能当指标」答不出

**现象**：检查问题「structlog 都能记耗时和成败了，为什么还要 metrics？」→「我不清楚」。

**原因**：没有建立「明细 vs 汇总」的成本模型。

**讲法**：日志=每笔订单的小票，指标=账本上的日销售额；查「这个月赚多少」不会去翻 100 万张小票。三个硬伤：贵、慢、存不久。

### 练习 1：不会写 → Claude 直接写

用户明确说「我不会写，你写下」。按规则直接给实现并逐行讲：

```python
counter = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "status"],
    registry=registry,
)
counter.labels(method="GET", status="200").inc()
counter.labels(method="GET", status="200").inc()
counter.labels(method="POST", status="201").inc()
return counter
```

**用户追问 1**：「`"Total HTTP requests"` 这行是在干啥？」

→ 是 HELP 说明文字，导出成 `# HELP` 行；给人看的元数据，不参与计算；Grafana 悬停显示；API 位置参数必填。

**用户追问 2**：「`registry=registry` 这行是什么？」

→ 指标注册表。左边是构造函数的参数名，右边是函数收到的变量；意思是「登记到测试传进来的表」。不写会进默认全局表：测试导出自己的空表看到 `None`，且重复创建同名指标报 `Duplicated timeseries in CollectorRegistry`。

```python
Counter('foo_total', 'first')
Counter('foo_total', 'second')
# ValueError: Duplicated timeseries in CollectorRegistry: {'foo', 'foo_created', 'foo_total'}
```

前端类比：Vue 全局 store vs 每个测试独立 new 一个 store；和第 18 项 httpx 测试的独立测试库同理——**隔离状态**。

### 练习 2：写不下去 → Claude 直接写

```python
gauge = Gauge("active_ws_connections", "Current WebSocket connections", ["room"], registry=registry)
child = gauge.labels(room=room)
for _ in range(connect):
    child.inc()
for _ in range(disconnect):
    child.dec()
return gauge
```

讲解要点：`range(n)` 恰好循环 n 次；`_` 是「占位、不用这个变量」的约定；Gauge 的 `inc(n)` 也能带数量，但按 connect/disconnect 语义写循环更直白。

### 练习 3：一次做对

只填了 `histogram.observe(d)` 这个空，5 条断言全过。说明「Histogram 记录用 observe」已掌握。

### 练习 4：拼写错误 + 行尾空格

**现象**：

```
AttributeError: 'str' object has no attribute 'startswidth'
```

**原因**：`startswith` 拼成了 `startswidth`。

**修复**：改回 `startswith`；顺手删掉 `line.strip()` 行尾多余空格。

用户还问过「空行和 # 开头的注释跳过怎么写」，给的写法：

```python
line = line.strip()
if not line or line.startswith("#"):
    continue
```

讲解：先 `strip` 再判断，`"   "` 剪完变空串；Python 空字符串是假值，`not line` 即「是空行」；不能用 `"#" in line`（label 值里可能有 #，会误杀）。

### 练习 5：一次做对

```python
if curr_value >= prev_value:
    increase = curr_value - prev_value
else:
    increase = curr_value
return increase / elapsed_seconds
```

补充：真实 `rate()` 是多采样点 + 多次重启逐段累加；`increase()` 是窗口总增长量。

### 练习 6：一次做对

```python
total = buckets[-1][1]
target = total * 0.95
for le, count in buckets:
    if count >= target:
        return le
```

强调 `>=`：等于 95% 也算达标；真实实现桶内插值；无数据时真实实现返回 NaN。

### 练习 7：直接写

用户要求「你写下练习7」。实现见 `practice.py` 的 `create_app()`。讲解重点：

- 中间件必须**先 `await call_next(request)` 再计数**，否则拿不到 `response.status_code`
- `/metrics` 的计数发生在 `generate_latest` 之后，所以本次返回内容里看不到自己
- `generate_latest` 返回 **bytes**，用 `Response(content=..., media_type=CONTENT_TYPE_LATEST)`

### 检查题：up=0 vs Counter 不涨

用户答：前者服务挂了，后者没请求了 —— **正确**。

补充：`up=0` 是「抓不到」，可能是进程崩、端口不通、网络、配置错；Counter 不涨可能只是凌晨没流量。`up=0` 直接告警；QPS 要对比历史基线再告警。

### 环境问题：WSL 里怎么在资源管理器打开项目

- WSL 终端执行 `explorer.exe .`
- 或资源管理器地址栏输入 `\\wsl.localhost\Ubuntu-22.04\home\zhibo\backend_ai`
- 提醒：不要用 Windows 侧删除/移动 `.venv` 或项目目录

---

## 四、真实环境与端到端验证

### 环境（WSL Ubuntu 22.04，首次学习时）

系统没有 pip（`No module named ensurepip`）、没有 Docker（WSL 集成未开启）。

- 安装 `uv 0.13.14`，在项目根创建 `.venv`（Python 3.10.12）
- 安装：`prometheus-client 0.26.0`、`fastapi 0.162.5`、`uvicorn 0.54.0`、`httpx 0.29.0`
- 独立二进制（无 Docker）：
  - `~/.local/opt/monitoring/prometheus-3.16.0.linux-amd64/`
  - `~/.local/opt/monitoring/grafana-v11.5.2/`

### 环境（macOS 15.6 / arm64，2026-12-14 补充）

Docker Hub 直连和本机代理都不通，改用 Homebrew 原生二进制：

- `brew install prometheus grafana` → Prometheus 3.17.0、Grafana 13.4.0
- `prometheus-client 0.26.0` 装进项目 `.venv`（pip 直连 TLS 断，用清华镜像）
- 启动脚本 `start_demo_mac.sh`：二进制路径用 `brew --prefix` 解析；端口检查用 `lsof`（macOS 没有 `ss`）
- Grafana 仪表盘目录从写死路径改为环境变量 `GF_DASHBOARDS_PATH`（Grafana provisioning 支持 `$VAR` 展开），WSL 脚本同步更新

macOS 上验证到的两个坑（已修）：

1. 复用 `/tmp/prometheus28-data` 旧 TSDB：重启后查询立刻返回上一轮数据，`check.py --wait` 的就绪判断直接被误导 → 启动时先 `rm -rf` 数据目录
2. targets 在首次抓取完成前 `health=unknown`，不能用 `up` 查询代替就绪判断 → `wait_ready` 改为读 `/api/v1/targets` 的 `health`，并要求 5xx 速率已出现（`rate` 需要窗口内两个采样点）

结果：`check.py --wait 90` 冷启动 **10 项全绿**。

### 演示栈

| 组件 | 地址 | 说明 |
|------|------|------|
| FastAPI `app.py` | http://localhost:8000 | `/hello`、`/slow`、`/error`、`/metrics` |
| Prometheus | http://localhost:9090 | `/targets`、`/graph`、HTTP API |
| Grafana | http://localhost:3000 | 数据源 + 「Todo API 监控」面板 |

`start_demo.sh` / `stop_demo.sh` 一键启停；`load.py` 持续制造 70% 成功 / 25% 慢 / 5% 错误流量。

### 验证结果

`check.py --wait 60` **10 项全绿**：

```
✅ Prometheus /-/healthy
✅ up{job=todo-api} == 1
✅ target health == up
✅ QPS > 0（Counter 在增长）
✅ 5xx 速率 > 0（错误分支被统计）
✅ 延迟样本数 > 0（Histogram 在记录）
✅ P95 查询有值
✅ Grafana 健康检查
✅ 数据源 prom-ds 已加载
✅ 仪表盘「Todo API 监控」已加载
```

### 现场演示：杀掉服务看 up

```
杀掉前 up = 1
杀掉后 up = 0   ← 2 秒内被发现（scrape_interval=2s）
重启后 up = 1
```

这就是「知道服务是死是活」最直接的证据：不需要业务代码做任何事，`up` 是 Prometheus 主动探测的结果。

### Claude 自己踩的坑（记录下来）

1. 练习测试块里把 `/hello` 调了 3 次（`check(...)` 的参数里又调了一次），会导致计数 3≠2；改成先存 `first = client.get(...)`。
2. `load.py` 起初只捕获 `urllib.error.URLError`，旧 app 被 kill 时抛 `ConnectionResetError` 直接崩掉；`ConnectionResetError` 属于 `OSError`，改为捕获 `(OSError, http.client.HTTPException)`。
3. 早先演示用的 uvicorn 子进程没被 `kill $!` 杀掉（`cd && ... &` 的 `$!` 是子 shell），端口 8000 被占；用 `ss -ltnp` 找到 8621 杀掉后重启。
4. Grafana 首次 HEAD 检查超时（`dl.grafana.com` 偶发慢），重试后 200；最终用 11.5.2 官方二进制。

---

## 五、踩坑速查表

| 错误写法 / 现象 | 报错 / 结果 | 正确写法 |
|----------------|------------|---------|
| 活跃连接数用 `Counter` | 无法表达「断开」、数字只增 | `Gauge` + `inc()/dec()` |
| `Counter(...)` 不传 `registry` | 测试导出空表看到 `None`；重复创建报 `Duplicated timeseries` | 显式 `registry=registry` |
| 已实现函数里留着 `# TODO` | 以后阅读误以为没实现 | 完成后清理（本次已清） |
| `line.startswidth("#")` | `AttributeError: 'str' object has no attribute 'startswidth'` | `line.startswith("#")` |
| 用 `"#" in line` 跳过注释 | label 值含 `#` 会被误杀 | `line.startswith("#")` |
| 空行判断 `line == "  "` | 漏掉其他空白组合 | 先 `line.strip()`，再 `if not line` |
| 用 `split(" ")` 切指标行 | label 值含空格时切错 | `line.rsplit(" ", 1)` 从右切一刀 |
| 直接看 Counter 原始值 | 只知道累计，不知道当前速率 | `rate(counter[5m])` |
| `rate` 忽略重启 | 重启后算出负增长 | `curr < prev` 时按 `curr` 算 |
| 把 Histogram 桶当区间计数 | 「0.1~0.25 之间 1 个」 | 桶是**累计**：`≤0.25 共 2 个` |
| P95 用 `>` 判断 | 正好 95% 的桶被跳过 | `count >= target` |
| 以为 Prometheus 被动接收 | 配置里没有 push 地址 | 是 **pull**：Prometheus 定时抓 `/metrics` |
| 中间件先计数再 `call_next` | 拿不到 `status_code` | 先 `await call_next`，再计数 |
| `generate_latest()` 直接返回 | FastAPI 报无法序列化 bytes | `Response(content=..., media_type=CONTENT_TYPE_LATEST)` |
| 以为 Grafana 存数据 | 换 Prometheus 地址面板空 | Grafana 只是可视化，数据在 Prometheus |
| `up=0` 就认定进程崩了 | 可能网络/配置问题 | 先看 `/targets` 的 lastError，再查进程和端口 |

---

## 六、一句话总结

**指标是服务的仪表盘：业务代码负责埋点（Counter/Gauge/Histogram + `/metrics`），Prometheus 负责定时抓取和存储（pull + `up` + PromQL），Grafana 负责把查询结果画成人能看的面板。** 判断服务死活看 `up`，判断快慢看延迟分位数，判断错误看 5xx 速率，三者组合才是完整的「可观测」。
