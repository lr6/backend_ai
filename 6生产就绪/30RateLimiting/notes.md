# 第六阶段 · 30 Rate Limiting（限流）

2026-12-19 完成 · [练习代码](practice.py) · 6 道练习，27 项测试通过

## 一、知识点讲解

### 为什么短信按钮已经有倒计时，后端还要限流？

前端把按钮禁用 60 秒，只能约束这个页面上的操作。用 Apifox 或 Postman 可以直接请求接口。服务器需要自己判断谁在多长时间内可以调用多少次，超过额度返回 HTTP 429 Too Many Requests。

拿到「每个用户每分钟 100 次」一开始不知道怎么实现。把数字缩成 3，用用户 42 的短信请求走一遍，就能看清楚每一步存什么、数什么。

### 两种窗口的关键区别

| 练习 | 窗口内存什么 | 做判断的时刻 | 拒绝条件 | TTL 的作用 |
|---|---|---|---|---|
| 1 固定窗口 | 每个用户一个计数器，包含被拒绝的尝试 | INCR 后，已包含本次 | `count > limit` | 第一次设置，决定窗口何时结束 |
| 2–4 滑动窗口 | 每次已放行请求的时间戳 | 写入前，尚未包含本次 | `count >= limit` | 放行后刷新，用于回收闲置的整个集合 |

本章固定窗口从首次请求开始计时。第 0 秒放行 1 次，第 59 秒放行 2 次，第 60 秒整个计数器过期，第 61 秒又能放行 3 次。每个窗口都遵守上限，短短 2 秒内却放行了 5 次。若每次尝试都重置 TTL，效果就像前端防抖，用户每 10 秒重试一次会不断推迟过期。

滑动窗口每次只看 `(now - seconds, now]`。第 61 秒往回看 60 秒，第 0 秒的记录已经过期，第 59 秒的两条仍有效，只能再放行 1 次。单独存一个数字无法区分「第 1、2、3 秒」与「第 50、55、60 秒」这两组请求。

### 为什么选 Redis Sorted Set？

`member` 用唯一请求 ID，`score` 用时间戳。不同 member 可以同分，同一秒两次请求都能留下。重复 member 会更新 score，类似 JavaScript 的 `Map.set()`。先写入 a=59、b=59，再写入 a=70，最终有两个成员，按分数依次是 b=59、a=70。删除分数不大于 60 的成员后只剩 a。

```python
redis.zremrangebyscore(key, "-inf", now - seconds)
count = redis.zcard(key)
```

`-inf` 代表负无穷。Redis 默认包含两个范围端点，所以恰好落在窗口左边界上的旧请求也会被删掉。删除命令返回删除数量，ZCARD 才返回剩余数量。

### 为什么顺序测试全绿还会超限？

只剩 1 个名额时，请求 A 和 B 可能都读到 count=2，又都写入。限制是 3，实际留下 4 条。曾提出用锁，这能解决互斥问题。本章把清理、计数、判断和写入放进同一段 Redis Lua 脚本，其他请求不能插入中间。脚本执行出错不会自动回滚之前已执行的写入。

Python 返回三引号包围的字符串，Redis 执行字符串里的 Lua。测试用下面的调用把参数送过去。

```python
result = db.eval(script, 1, key, now, limit, seconds, request_id)
```

| Python 传入 | Lua 读取 | 原因 |
|---|---|---|
| 1 | 指定后面有 1 个 key | 与限流次数无关 |
| key | `KEYS[1]` | Lua 数组下标从 1 开始 |
| now、limit、seconds | `tonumber(ARGV[1])` 到 `tonumber(ARGV[3])` | 传入时是字符串，比较和运算前转数值 |
| request_id | `ARGV[4]` | 保留字符串身份 |

`local` 声明局部变量，`if ... then ... end` 划分条件块。先清理再计数，达到上限就 `return 0`，剩下的路径才执行下面三行。

```lua
redis.call("ZADD", key, now, request_id)
redis.call("EXPIRE", key, seconds)
return 1
```

**为什么把 EXPIRE 放在 ZADD 后？** 第一次请求时 key 还不存在，先 EXPIRE 不会生效。只在第一次设置也不够。第 0 秒请求 A、第 50 秒请求 B，若第 60 秒删掉整份集合，刚存了 10 秒的 B 就丢了。每次放行后续期，才能让最后一条记录保留完整窗口。拒绝提前返回，不会续期。时间戳清理决定哪些请求有效，TTL 负责用户不再访问时回收闲置 key。

### 如何选择 slowapi 的 key？

最初提议用 Token + URL。刷新 Access Token 后，同一用户可能拿到新额度。登录后使用已验证身份中的稳定用户 ID，测试由中间件模拟认证，写入 `request.state.user_id`。登录前可以按 IP 限流，但一个办公室可能共享公网 IP，必要时还要考虑账号维度。

完整 URL 容易把不同资源 ID 拆成多个额度。提出只取 `/todos`，适合整组接口共享额度。若要分别限制列表、详情和删除，可按路由模板、HTTP 方法和用户标识划分。练习用固定路径，没验证动态路径的归并。

```python
limiter = Limiter(key_func=user_key, storage_uri=redis_uri)

@app.api_route("/todos", methods=["GET", "POST"])
@limiter.limit("2/minute", per_method=True)
async def todos(request: Request):
    return {"ok": True}
```

应用还要注册 `RateLimitExceeded` 异常处理器，完整示例见练习 5 测试。给同一路径的 GET 和 POST 设置每分钟 5 次时，实测默认共用额度，GET 用完后 POST 直接 429。启用 `per_method=True` 后，两种方法各自到第 6 次才被拒绝。练习 5 将限额缩到 2，方便观察。

**为什么不给 user_key 加括号？** 类比 `button.addEventListener("click", handleClick)`。将函数传进去，收到请求后框架再调用。`user_key()` 会在初始化时立即调用，缺少 request。小测中 `a = hello` 保存函数，`b = hello()` 保存返回的字符串，`b()` 会触发 TypeError。

### 多个 Worker 共享什么？

每个进程都有独立内存。最初想到 WebSocket 的 Pub/Sub，但离线 Worker 会漏掉广播，恢复后少计请求。多个 Worker 连接同一个 Redis，使用一致的身份、路由和策略，就能共同扣减额度。这里配置的是 slowapi 的共享存储，练习 4 的手写 Lua 不会自动成为 slowapi 使用的算法。

## 二、练习纠错全记录

| 练习 | 对应知识点 | 测试结果 |
|---|---|---|
| 1 allow_sms | 首次 INCR、过期和含本次的计数 | 6/6 |
| 2 count_recent | 删除过期分数、统计剩余成员 | 3/3 |
| 3 allow_sliding | 顺序请求下只记录放行的请求 | 5/5 |
| 4 sliding_script | Lua 原子执行、同秒请求、独立用户、窗口边界 | 6/6 |
| 5 user_key、build_limiter | 身份回调、按 HTTP 方法独立限流 | 6/6 |
| 6 build_shared_limiter | 两个独立 FastAPI 应用共享 Redis | 1/1 |

### 练习 1–3

1. 先拆成 f-string 生成 key、INCR 取新值两行。判断条件写对，首次只过 5/6。用户 7 配置 30 秒，调用记录却是 60 秒。把写死的常量换成参数 seconds 后全绿。最后的布尔分支也可简写为 `return count <= limit`。
2. 清理和计数都正确，却额外调用了 `zadd`。测试对象只提供清理和计数方法，报 AttributeError。这里负责查询剩余数，是否写入要等调用方做决定。删掉额外写入并直接返回 ZCARD 后全绿。
3. 复用 count_recent 后，能正确判断和写入，却只有拒绝场景通过。检查调用记录发现 Redis 操作与预期完全一致，返回值却一直是 False。原来 if 内写完仍会走到末尾。把 `return True` 放进放行分支，由 2/5 变为 5/5。

### 练习 4 的排错顺序

1. 初学 Lua，把 ZCARD 拼成 ACARD，补学 local、then、end 和返回值约定。参数值能读对，需要记住 ARGV 原始类型是字符串。
2. 五个变量独立在 Redis 中验证正确，但 Python 先返回了一个空模板，又在外面写了 `script """`，触发 SyntaxError。移进原来的 return 三引号内后，脚本能执行。此时尚无 Lua return，Python 收到 None。
3. 清理范围反复改了几次。用 now=120、seconds=60、记录 [59,60,70] 逐步定位。

| 传入的上下界 | 实际结果 | 原因 |
|---|---|---|
| now, seconds | [59,60,70] | 下界 120 大于上界 60 |
| seconds, now | [59] | 删除了 60 到 120，误删有效记录 |
| 再次写成 now, seconds | 两组案例都没有删除 | 窗口长度不能直接充当时间边界 |
| 只传 now - seconds | Wrong number of args | 遗漏最小值 |
| "-inf", now - seconds | [70] | 正确删除所有不大于 60 的记录 |

4. 复测 now=200、seconds=30 时，169 和 170 都被删除，171 留下。接着把 ZADD 顺序写成 request_id、now，Redis 报 value is not a valid float。交换后又把 request_id 写成 equest_id，提示不存在的全局变量。补回 r 后 20/20 通过。
5. Review 发现闲置 key 的 TTL 为 -1。能推断没有后续请求就不会再触发清理，但不确定 EXPIRE 放在 ZADD 前还是后。模拟首次请求确认要先创建 key，再设置 TTL。最后用真实 Redis 检查了放行续期和拒绝不续期。

### 练习 5–6

- 练习 5 首次通过。用 f-string 构造 `user:1001`，传入 user_key 函数本身。同 IP 下用户 1001 和 1002 各自 GET 两次成功、第三次被拒绝。1001 的 POST 独立计数，切回 GET 仍是 429。
- 练习 6 首次通过。同一用户请求两个应用 A → B → A，状态依次为 200、200、429。地址取自参数，测试不需要占用默认 Redis 端口。
- 代码 Review 发现 return 前单独写了一行 `user_key`。Python 在这里取得函数对象后直接丢弃，不会调用或注册它。可删掉这行，保留构造器参数 `key_func=user_key`。多行写构造参数便于读清每个选项。

## 三、踩坑速查

| 写法或做法 | 现象 | 修正 |
|---|---|---|
| 每次 INCR 都重设 TTL | 持续请求时固定窗口一直不结束 | 仅 count 为 1 时设置 |
| 时间戳同时作 member 和 score | 同秒请求覆盖 | 唯一 ID 作 member |
| 写完 ZADD 后继续走到 return False | 记录成功却返回拒绝 | 在放行分支立即返回 |
| 只传一个清理边界 | 参数数量错误 | 同时传下界和上界 |
| ZADD 把成员放在分数之前 | 无法解析浮点数 | key、score、member |
| 首次写入前 EXPIRE | 空 key 设置失败 | 放行时先 ZADD 后 EXPIRE |
| 初始化时调用 user_key() | 缺少 request | 传递 user_key |
| 每个 Worker 单独计数或靠广播同步 | 额度放大或消息遗漏 | 统一 storage_uri 和计数维度 |

## 四、复现与额外验证

在项目根目录执行 `.venv/bin/python 6生产就绪/30RateLimiting/practice.py`。运行环境为 Python 3.12.9、FastAPI 0.141.1、slowapi 0.1.10、limits 5.8.0、redis-py 8.1.0、Redis Server 8.10.3。练习 4 和 6 需要本机 PATH 中有 redis-server，测试自动启动临时实例，通过 Unix socket 连接并在结束时关闭。Starlette 1.6.0 对 TestClient 使用 httpx 0.28.1 给出了弃用提示，本次测试仍能运行。

以下是课堂额外实测，未计入文件里的 27 项。

- 20 个并发请求争最后一个名额，放行 1 个、拒绝 19 个，最终共 3 条记录。
- 首次 TTL 60 秒，手动缩到 10 秒后再次放行恢复为 60 秒。再次缩到 10 秒，拒绝后仍为 10 秒。另设 1 秒窗口，等待 1.1 秒后 key 已消失。
- 4 个独立 Python 进程分别用 TestClient 为同一用户各发 100 次请求。每分钟限 100 次，默认内存模式放行 400 次，共享 Redis 后放行 100 次、拒绝 300 次。
