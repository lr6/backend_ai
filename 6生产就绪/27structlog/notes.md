# 27 structlog — 学习笔记

> 日期：2026-12-08 ~ 2026-12-09
> 环境：`structlog 26.1.0`（装在项目 `.venv`）
> 练习：`practice.py`（6 练习全绿）
> 集成：`app.py` + `check.py`（FastAPI 中间件，26 项断言全绿）

---

## 一、为什么 `print()` 不算日志

`print("用户登录失败", username)` 输出的是一段**给人看的文本**，机器拿它没办法：

| 缺的东西 | 后果 |
|----------|------|
| 级别（level） | 没法只看 error；生产环境通常只收 warning 以上 |
| 时间戳 | 不知道事件发生的时间点（采集时间不等于发生时间） |
| 结构化字段 | 没法按字段精确过滤（`grep "42"` 会命中端口、行号等） |
| 来源 | 分不清哪行日志来自哪个模块 |
| 开关 | 删 `print` 要改代码重发；级别是运行时配置 |

结论：**日志 = 带级别和结构化字段的事件记录**。

生产环境机器想要的形状：

```json
{"event": "login_failed", "level": "warning", "timestamp": "2026-12-08T10:31:22Z", "user_id": 42, "ip": "1.2.3.4"}
```

---

## 二、知识点讲解

### 1. structlog 的核心模型：logger = 不可变上下文

`bind()` **不修改自己**，而是复制一份并追加字段，返回新 logger。

实测：

```python
log = structlog.get_logger()
log_a = log.bind(user_id=42)
log_a.info("todo_created")
log_b = log_a.bind(list_id=7)
log_b.info("member_added")
log.info("plain")
```

```
[info] todo_created   user_id=42
[info] member_added   list_id=7 user_id=42
[info] plain
```

| logger | 字段 |
|--------|------|
| `log` | 空 |
| `log_a` | user_id=42 |
| `log_b` | user_id=42 + list_id=7 |

`log_a` 打完第一条后**没有** list_id；`log_a is log_b` 为 False。

前端类比：`const a = {...log, user_id: 42}`、`const b = {...a, list_id: 7}`，父对象永不被污染。

为什么重要：每个请求 `bind(request_id=...)` 得到自己的 logger，并发再高也不串字段。原地修改会线上互相覆盖。

### 2. `**` 的打包 / 拆包对称关系

```python
def scoped_logger(base, **fields):   # 打包：调用时的关键字参数收进 dict
    return base.bind(**fields)       # 拆包：dict 展开成关键字参数

scoped_logger(log, user_id=42)       # fields == {"user_id": 42}
                                     # base.bind(user_id=42)
```

`bind` 只收**关键字参数**，`bind({...})` 会 TypeError。

### 3. 配置：processors 链 + wrapper_class

```python
structlog.configure(
    processors=[...],
    wrapper_class=structlog.make_filtering_bound_logger(logging.WARNING),
)
```

**processors**：每条日志先成为 `event_dict`，依次流经每个 processor：

```
log.warning("warning_msg", user_id=42)
  → {"event": "warning_msg", "user_id": 42}
  → [add_log_level]   加 "level"
  → [ConsoleRenderer] dict → 彩色字符串
  → PrintLogger 打印
```

**wrapper_class**：决定 logger 的方法行为。`make_filtering_bound_logger(30)` 之后，`debug()` / `info()` **调用时就直接 `return None`**，不构造 event_dict、不走链。

源码原话：低于 `min_level` 的方法 "only consist of a ``return None``"。

- 为什么不在渲染时过滤：高频接口 debug 每秒几万次，生产只看 warning 以上，构造再丢是纯浪费。
- 对应第 24 项索引的思路：能在入口拦住的事，不要做完再筛。

**`reset_defaults()`**：`configure` 改的是**全局**配置（类似 `axios.defaults`），测试之间要重置。

### 4. processor = 普通函数

签名固定 `(logger, method_name, event_dict)`：

- 返回 dict → 继续流向下一个
- 返回 str → 当作最终结果（Renderer 就是这样）
- `raise structlog.DropEvent` → 丢弃这条日志
- 顺序即列表顺序

脱敏 processor（练习 3）：

```python
def redact(logger, method_name, event_dict):
    return {k: v for k, v in event_dict.items() if k not in ("password", "token")}
```

- 新建 dict 返回，不改入参
- 日志会进 Loki/ELK/云日志，访问权限常比数据库宽；密码/token 进来 = 哈希密码白做
- 脱敏要放在**写出去的最后一刻**统一做，不能靠每个调用点自觉

### 5. 请求级上下文 `bound_contextvars`

```python
from structlog.contextvars import bound_contextvars

with bound_contextvars(request_id="r1", user_id=42):
    log.info("inner_1")
    deep_function()      # 不用传参，自动带 request_id / user_id
    log.info("inner_2")
log.info("outer")        # 字段自动消失
```

- 块内所有日志自动带上字段；退出 `with` 自动清理（contextvars token 机制）
- 前提：`processors` 里必须有 `structlog.contextvars.merge_contextvars`，否则存了没人读
- 字段在**打日志那一刻**查当前上下文，所以函数定义在哪不重要，调用在块内就行
- Vue 类比：`provide` / `inject`，作用域结束自动消失

`bind` vs `bound_contextvars`：

| | 显式 bind | bound_contextvars |
|---|---|---|
| 作用域 | 拿着 logger 的地方 | 当前执行上下文（with 块） |
| 跨函数 | 要传 logger | 自动 |
| 场景 | 脚本、单函数 | Web 请求、中间件 |

中间件里用不带 with 的版本：`bind_contextvars(...)` + `finally: clear_contextvars()`。

### 6. 异常日志 `log.exception`

- 等价于 `log.error` + `exc_info=True`
- **必须在 `except` 块里调用**，Python 才知道「当前异常」是哪个
- 没有 `format_exc_info`（或 ExceptionRenderer）时，event_dict 里只有 `exc_info: True`；加了之后才有 `"exception": "Traceback ..."` 字符串
- 没有 traceback 的错误日志只能说明「失败了」，不能说明「哪一行、为什么」

### 7. 渲染器：开发 vs 生产

| 渲染器 | 输出 | 场景 |
|--------|------|------|
| `ConsoleRenderer` | 彩色、对齐 | 本地开发 |
| `JSONRenderer` | 一行 JSON | 生产，日志采集系统 |

生产链示例（实测输出）：

```python
structlog.configure(processors=[
    structlog.contextvars.merge_contextvars,
    structlog.processors.add_log_level,
    structlog.processors.TimeStamper(fmt="iso"),
    structlog.processors.format_exc_info,
    structlog.processors.JSONRenderer(),
])
```

```
{"user_id": 42, "list_id": 7, "event": "todo_created", "level": "info", "timestamp": "2026-12-09T10:37:25.564164Z"}
```

渲染器本身就是 processor：`JSONRenderer()` 实例化后，用 `(logger, method_name, event_dict)` 调用，返回 JSON 字符串。

### 8. FastAPI 集成（`app.py` / `check.py`）

```python
@app.middleware("http")
async def request_context(request, call_next):
    clear_contextvars()                                   # 兜底清上一次
    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
    bind_contextvars(request_id=request_id, method=request.method, path=request.url.path)
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("request_failed")                   # 自动带 request_id/path
        raise
    else:
        log.info("request_finished", status=response.status_code, duration_ms=...)
        response.headers["x-request-id"] = request_id     # 回显，便于客户端排查
        return response
    finally:
        clear_contextvars()                               # 成功失败都清
```

验证覆盖（26 项断言）：

1. 每行日志都是合法 JSON，含 event/level/timestamp
2. 中间件绑的字段出现在端点日志里（端点没传任何参数）
3. 客户端 `X-Request-ID` 复用；不传自动生成 12 位 hex；响应头回显
4. 两个请求的 request_id 互不串
5. 异常请求：`request_failed` + traceback；没有 `request_finished`
6. 请求外日志不带 request_id / path（上下文已清）

---

## 三、练习 ↔ 知识点映射

| 练习 | 内容 | 对应知识点 |
|------|------|-----------|
| 1 | `scoped_logger` | bind 不可变、`**` 打包/拆包 |
| 2 | `levels_logged` | configure / processors / wrapper_class 过滤 |
| 3 | `redact` | processor 签名、脱敏、不改入参 |
| 4 | `request_scope` | bound_contextvars 传播与自动清理 |
| 5 | `safe_divide` | log.exception、except 内调用、format_exc_info |
| 6 | `render_json` | 渲染器即 processor、JSONRenderer |
| 集成 | app.py + check.py | 中间件、request_id、请求隔离、异常路径 |

---

## 四、练习过程中的问题与纠错

### 探底：两题全「不知道」

- Q1「现在怎么打日志、print 有什么问题」→ 不知道
- Q2「想搜索 user_id=42 的失败记录，日志该长什么样」→ 不清楚

处理：直接从「print 缺什么」讲起（级别/时间戳/结构化字段/来源/开关）。

### bind 行为：答「不清楚」

提问：`log_a.bind(list_id=7)` 后 `log_a` 是否还有 list_id？三条日志各带什么？

处理：直接讲解 + 实跑输出证明；补前端不可变更新类比。

### 练习 1：三轮才过

| 轮次 | 写法 | 问题 |
|------|------|------|
| 1 | `log = get_logger(); log.bind(fields)` | 没用 base；bind 传位置参数 |
| 2 | `log.bind(log)` + `for key, val in fields` | 仍未用 base；bind 位置参数 TypeError；遍历 dict 拿 key 后解包失败；返回值丢失 |
| 3 | 同上结构 | 同样的模型错误重复出现 |

根因：以为 `bind` 是「往对象里塞字段」，需要循环逐个绑；没建立「复制 + 返回新对象」和 `**` 拆包的模型。

解决：Claude 写出正确一行 `return base.bind(**fields)`，用「打包/拆包对称」讲透。

### 练习 2：要求直接写答案；随后「看不懂」

处理：拆成四块积木分别实跑演示：

1. `io.StringIO` + `redirect_stdout`：把屏幕换成内存字符串
2. `getattr(logging, "WARNING")` → 30，级别就是数字
3. `configure`：processors 链 + wrapper_class 过滤
4. `reset_defaults`：全局配置归零

### 检查题「debug 那行发生了什么」：答「不知道」

正确答案 B：方法直接空转，什么也不构造。用源码 docstring（"return None"）证明，并连到第 24 项索引思路。

### 练习 3–6：用户要求 Claude 写

逐行讲解，尤其：

- 练习 3：推导式新建 dict（不改入参）；`logger, method_name` 必须留
- 练习 4：contextvars 在打日志那一刻查；退出自动恢复
- 练习 5：`try` 里只放可能出错的那一句；`return None` 提前返回
- 练习 6：`JSONRenderer()` 先实例化再按 processor 签名调用

### Claude 自己的错误（已纠正）

讲解练习 2 时说「logger 必须在 `redirect_stdout` 的 with 块里创建」——**不准确**。structlog 的 `get_logger()` / `bind()` 返回懒代理，**第一次打日志时**才真正创建 PrintLogger；且 `PrintLogger.msg` 在 `file is stdout` 时用 `file=None` 调用 `print`，即渲染时取**当前** `sys.stdout`。所以只要**打日志的动作**在 `with` 里，捕获就成立。已在讲解中向用户更正。

---

## 五、踩坑速查表

| 错误写法 | 报错 / 现象 | 正确写法 |
|----------|------------|---------|
| `base.bind(fields)` | `TypeError: bind() takes 1 positional argument but 2 were given` | `base.bind(**fields)` |
| `log = structlog.get_logger()` 忽略 base | 新 logger 丢了已有上下文，测试挂 | 从传入的 logger 继续 `bind` |
| `for key, val in fields:` | `ValueError: not enough values to unpack`（遍历 dict 只得 key） | 不需要循环；要遍历键值对用 `fields.items()` |
| `log_result.bind(key=val)` | 参数名成了字面 `key`；且返回值被丢弃 | `logger = logger.bind(...)` 或用 `**fields` 一次绑完 |
| `make_filtering_bound_logger("warning")` | 字符串在新版可接受，但旧版要数字 | `getattr(logging, "WARNING")` |
| 没配 `merge_contextvars` | `bound_contextvars` 设了字段但日志里没有 | processors 第一位加 `structlog.contextvars.merge_contextvars` |
| `log.exception` 写在 `except` 外 | 没有 traceback，`exc_info` 无效 | 只在 `except` 块内调用 |
| 缺 `format_exc_info` | event_dict 里只有 `exc_info: True`，看不到异常 | 链里加 `structlog.processors.format_exc_info` |
| `structlog.processors.JSONRenderer(None, "info", d)` | `JSONRenderer` 实例不可调用 | `JSONRenderer()(None, "info", d)` |
| 自定义 processor 返回 None | 后续 processor 收到 None 崩溃 | 必须返回 dict / str / raise `DropEvent` |
| 把 `list.append` 直接当 processor | `TypeError: append() takes exactly one argument` | 包一层 `def collect(logger, method, event_dict)` |
| 全局 configure 测试之间不重置 | 前一个测试的配置污染后一个 | `structlog.reset_defaults()` |
| 请求结束不 `clear_contextvars` | 下一个请求带上一个请求的 request_id | 中间件 `finally: clear_contextvars()` |
