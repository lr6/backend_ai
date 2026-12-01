# 26 WebSockets — 学习笔记

> 第五阶段 · 学习项 26。练习文件：`practice.py`（6 个练习，18 项断言全绿）。
> 环境：FastAPI 0.141.1 / starlette 1.6.0 / httpx 0.28.1，测试用 `TestClient.websocket_connect`。

---

## 一、知识点讲解

### 1. WebSocket 和 HTTP 的关系

- 前端 `new WebSocket("ws://...")` 的第一步，网络上是一条**普通 HTTP 请求**，带
  `Connection: Upgrade` + `Upgrade: websocket` + `Sec-WebSocket-Key` 头。
- 服务器回 **`101 Switching Protocols`**，同一条 TCP 连接被"征用"：之后跑的不再是 HTTP
  请求/响应，而是 WebSocket **帧**，双方随时可以发（全双工）。
- **HTTP 为什么做不到服务器主动推**：请求/响应是一次性的，`Request`/`Response` 对象用完即弃；
  两次请求之间，服务器手里没有任何"活着的、能随时写"的通道指向客户端。轮询的本质就是
  客户端不断制造新请求，给服务器制造"回话的机会"。
  （keep-alive 只是复用 TCP，语义上仍是一个响应对应一个请求，服务器不能主动发。）

### 2. FastAPI 端点

```python
@app.websocket("/ws/echo")
async def echo(websocket: WebSocket):
    await websocket.accept()          # 必须先 accept 才能收发
    try:
        while True:
            msg = await websocket.receive_text()
            await websocket.send_text(f"echo: {msg}")
    except WebSocketDisconnect:       # 正常断开信号，不是错误
        pass
```

| | 普通 HTTP 路由 | WebSocket 端点 |
|---|---|---|
| 参数 | `Request` / Body 模型 | `websocket: WebSocket` |
| 回话 | `return` 响应（一次） | `send_text` / `send_json`（可多次） |
| 接收 | 请求体读一次 | `receive_text` / `receive_json`（循环反复读） |
| 结束 | 函数返回 = 响应发了 | 函数退出 = **连接关** |
| 断开 | 无所谓 | `WebSocketDisconnect` |

- **函数体 = 这条连接的一生**，`while True` 是常态。
- 端点函数 return 后框架关闭连接，前端拿到的是 **`onclose`（code 1000，正常关闭）**，
  不是 `onerror`。`onerror` 只对应协议错误/握手失败/网络异常。

### 3. 连接管理 ConnectionManager

```python
class ConnectionManager:
    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, websocket):
        await websocket.accept()      # 先握手
        self.active.append(websocket) # 再登记"连接对象本身"

    def disconnect(self, websocket):
        self.active.remove(websocket) # 按值删除：remove，不是 pop（pop 收下标）

    async def broadcast(self, message):
        for ws in list(self.active):  # 拷贝一份再遍历，防边遍历边删导致漏发
            await ws.send_text(message)
```

- 服务器必须**握着连接对象本身**（"听筒"），光有客户端 id 不够。
- `list(self.active)`：`disconnect` 可能在别人 `broadcast` 期间 `remove`，
  边遍历边改列表会漏发/错位。
- 连接表是**进程内内存**——这是后面多进程问题的根源。

### 4. 房间

```python
self.rooms: dict[str, list[WebSocket]]   # {房间名: [连接...]}

async def join(self, room, websocket):
    await self.connect(websocket)
    self.rooms.setdefault(room, []).append(websocket)  # 取或建 + 追加

def leave(self, room, websocket):
    self.rooms[room].remove(websocket)   # 从房间名单按值删
    if not self.rooms[room]:             # 空列表 falsy → 房间空了
        del self.rooms[room]             # 删 key，避免"xxx: []"只增不减
    self.disconnect(websocket)           # 再从全局 active 移除

async def broadcast_to_room(self, room, message):
    for ws in list(self.rooms.get(room, [])):  # get 兜底，房间不在就空列表
        await ws.send_text(message)
```

- **`setdefault(key, default)`**：key 在返回已有值；不在就写入 default 再返回。
  一行完成"取或建"。
- **`get(key, default)` 只读不写**：key 不在时返回的临时列表没有存进 dict，
  对它 `append` 等于往一张马上被扔掉的纸上写字——**静默无效，不报错**。
- `del dict[key]` 删 key；空 list / 空 dict / "" / None / 0 都是 falsy。

### 5. JSON 事件协议（socket.io 事件模型的最小版）

```python
data = await websocket.receive_json()   # JSON 文本帧 → dict
kind = data.get("type")                 # 外部输入用 get，缺字段不 KeyError
if kind == "ping":
    await websocket.send_json({"type": "pong"})
elif kind == "echo":
    await websocket.send_json({"type": "echo", "text": data.get("text")})
else:
    await websocket.send_json({"type": "error", "message": "unknown type"})
```

消息自带 `type`，后端按类型分发，前端 `emit/on` 的事件名就是它。

### 6. WebSocket 鉴权

- 浏览器原生 WebSocket API **不能设置自定义请求头**，`Authorization: Bearer` 走不通。
  可选：① URL 查询参数 `?token=xxx`；② Cookie（httpOnly 也能自动带）；③ 连上后首条消息带 token。
- **URL 会进服务器/Nginx 访问日志**，token 有泄露风险；生产更推荐 cookie 或首消息。
- **顺序：先 `accept()`，再校验**：

```python
await websocket.accept()
if websocket.query_params.get("token") != "secret123":
    await websocket.close(code=1008)
    return
```

  先校验、不 accept 直接关 → 客户端只看到握手失败（`onerror`），**拿不到 1008**。
  accept 后再 close，close 帧能送达，前端 `onclose` 里能读 `e.code === 1008`
  （策略性拒绝，可据此"别重连，去登录"）。
- close 码：`1000` 正常、`1006` 异常断开（无 close 帧）、`1008` 策略性拒绝。
- `query_params.get("token")` 在缺 token 时返回 `None`，`None != "secret123"` 正好一并拒绝。

### 7. HTTP → WebSocket 主动推送

```python
notifier = ConnectionManager()          # 模块级：HTTP 和 WS 共享同一个对象

@app.websocket("/ws/notify")
async def notify_ws(websocket):
    await notifier.connect(websocket)
    try:
        while True:
            await websocket.receive_text()   # 什么都不做，只为感知断开
    except WebSocketDisconnect:
        notifier.disconnect(websocket)

@app.post("/notify")
async def notify(body: NotifyBody):
    await notifier.broadcast(body.message)
    return {"sent": len(notifier.active)}
```

- 两个端点共享**同一进程内存里的同一个 manager** 才能互相看见。
- `notify_ws` 的空 `receive_text` 循环**不能删**：服务器必须"收"才能感知对方断开
  （ASGI 把断开作为一条 receive 消息送达），否则死连接一直挂着。

### 8. 多进程、多实例与上线

- `manager.active` 在**单个 Python 进程内存**里。`uvicorn --workers 4` 或多容器部署时，
  每个进程一份 `active`，A 在 worker1、B 在 worker2 → A 的消息到不了 B。
- **sticky session 不解决**：它只保证同一客户端粘在同一 worker，不能把一个进程的消息送到另一个进程。
- **修法：Redis Pub/Sub**。每个 worker 起后台任务订阅公共频道；发送方 `publish`；
  所有 worker（包括自己）收到后，各自发给**本地**连接：

```
A → worker1 PUBLISH "chat" → Redis → worker1 订阅收到 → 发本地 A
                                   → worker2 订阅收到 → 发本地 B
```

- 发布者自己也会收到自己 publish 的消息，所以"包括发送者"天然成立；不想回显就带 `sender_id` 过滤。
- Redis Pub/Sub 不持久化（发完就忘），WebSocket 场景一般可接受；要可靠投递用 Streams/Kafka。
- **单 worker 部署用内存版就够**，别提前上 Redis。
- Nginx 必须放行升级：`proxy_set_header Upgrade $http_upgrade;`
  `proxy_set_header Connection "upgrade";`，并调大 `proxy_read_timeout`（默认 60s 会掐长连接）。
- **心跳**：TCP 半开连接（断电/断网收不到 close 帧）需要 ping/pong 定时探活，否则死连接永久占表。

---

## 二、练习 ↔ 知识点映射

| 练习 | 断言 | 对应知识点 |
|------|------|-----------|
| 1 echo | 3 | accept / receive_text / send_text / WebSocketDisconnect |
| 2 ConnectionManager | 4 | 连接表、connect/disconnect/broadcast、遍历拷贝、断开清理 |
| 3 房间 | 3 | `rooms` dict[str, list]、setdefault、leave 三步、get 兜底 |
| 4 JSON 事件协议 | 3 | receive_json / send_json、type 路由、防御式 get |
| 5 鉴权 | 3 | query token、accept → close(1008)、echo 循环 |
| 6 HTTP → WS 推送 | 2 | 共享 manager、POST 触发 broadcast、空 receive 循环感知断开 |

18/18 全绿（`../../.venv/bin/python practice.py`）。

---

## 三、练习纠错全记录

### 探底

- Q1 前端是否用过 WebSocket：**用过 socket.io 和原生 ws** → 跳过前端基础，重心放后端。
- Q2 聊天室 HTTP 能否实现：**能，轮询** → 方向正确；补讲轮询是"制造回话机会"的本质。

### 检查题 1：广播时服务器必须记住什么？

- 用户答：「一直拿着所有的客户端 id」——方向对一半。
- 纠正：不是 id，是**活着的连接对象本身**；光有 id 不知道往哪发（电话簿 vs 握着听筒）。

### 检查题 2：为什么 HTTP 做不到服务器主动推？

- 用户答：「我不知道」→ 直接讲解：请求/响应一次性、对象用完即弃、两次请求之间服务器手里没有通道。
- 对称类比前端：`await axios.get()` 结束后，浏览器不会在旧请求上继续推消息。

### 检查题 3：去掉 `while True` 会怎样？

- 用户答：后端不知道；前端「我觉得会直接 onerror」。
- 纠正：函数返回 = 服务器正常关连接 → 前端 **`onclose`，code 1000**；
  `onerror` 只对应协议错误/握手失败/网络异常。

### 练习 2：JS 写法迁移的连环坑（4 处）

| 用户写法 | 问题 | 正确写法 |
|----------|------|----------|
| `self.active.push(websocket.accept())` | JS 方法；且 `accept()` 未 await、返回 None，存进去的是协程对象 | `await websocket.accept()` 后 `self.active.append(websocket)` |
| `self.active.pop(websocket)` | Python `pop` 收**下标** | `self.active.remove(websocket)` |
| `self_active.send_text(message)` | async 方法漏 `await`，协程永不执行 | `await ws.send_text(message)` |
| 变量名 `self_active` | 名字无意义 | `ws` / `conn` |

- 用户主动问：「disconnect 按值删除，我不会」→ 教 `list.remove(value)`，
  对比 JS `arr.splice(arr.indexOf(x), 1)`。
- 用户说不会写 chat 端点 → 用自己写的练习 1 对照，只改三处
  （`manager.connect` / `manager.broadcast` / `disconnect`），一次写对。

### 练习 3：同名对象拿错 + dict-of-list 模式

用户初版三处 bug：

1. `rooms[room] = websocket` —— `rooms` 是模块级 `RoomManager` **实例**（不是 dict），
   类内应写 `self.rooms`；且覆盖整个房间为单条连接，第二个人进来就顶掉第一个。
2. `self.disconnect(self, websocket)` / `rooms.remove(room)` —— 绑定方法多传 self；
   并且删错了东西（应删房间里的连接、空了删 key）。
3. `self.broadcast(self, message)` —— 同样绑定问题；且 broadcast 是发所有人，不是房间。

用户主动提问：「`self.rooms.setdefault(room, []).append(websocket)` 不理解」
→ 讲解 setdefault 返回列表、存在则复用、不存在则写入；展开写法等价于
`if room not in self.rooms: self.rooms[room] = []` + `append`。

紧接着问：「`self.rooms.get(room, []).append(websocket)` 会怎样？」用户答不知道
→ **get 只读不写**：返回的临时列表不进 dict，append 静默失效、不报错。

又问 leave 看不懂 → 用 `{"red": [A, B]}` 走逐行表：A 离开列表变 `[B]`、key 保留；
B 离开变 `[]`、空列表 falsy 触发 `del`，key 消失；最后 `disconnect` 清 active。

### 练习 4

用户表示写不动 → Claude 写完并讲解：`receive_json` 拿 dict、`data.get("type")`
防御式读取（外部输入不用 `[]`，否则缺字段 KeyError 断连）、三分支 `send_json`。

### 练习 5

用户自己写了前 5 行：`accept` → `query_params.get("token") != "secret123"` →
`close(code=1008)` → `return` → `send_text("welcome")`，**逻辑全对**。
后半段 echo 循环与练习 6 由 Claude 补写（用户明确要求）。
遗留：练习 6 建议用户遮住代码默写一遍。

### 检查题 4：多 worker 下 B 能收到吗？

- 用户答：「不知道 B 能不能收到」。
- 讲解：进程隔离、每进程一份 active、sticky 不解决跨进程广播；Redis Pub/Sub 方案。
- 用户复述路径：**A → worker1 → publish 公共频道 → 所有订阅的 worker 收到 →
  各自发给本地客户端** —— 完全正确。
- 补充：发布者自己也订阅，会收到自己消息（广播含发送者）；Pub/Sub 不持久化；
  单 worker 用内存版即可。

### 测试框架踩坑（Claude 的锅）

- 练习未实现时端点没有 `accept`，TestClient 的 `websocket_connect` **永远等握手**，
  整份测试挂死（120s 超时才发现）。
- 修复：`signal.alarm(5)` 给每个测试加超时，超时记 ❌ 继续跑下一个。
  超时被中断后，其它连接仍正常工作（已验证）。

---

## 四、踩坑速查表

| 错误写法 | 现象 | 正确写法 |
|----------|------|----------|
| `list.push(x)` | AttributeError（JS 方法） | `list.append(x)` |
| `self.active.append(websocket.accept())` | 存进协程对象；没真正 accept | `await websocket.accept()` 后再 `append(websocket)` |
| `self.active.pop(websocket)` | TypeError：pop 收下标 | `self.active.remove(websocket)` |
| `send_text(...)` 不加 await | 协程不执行，消息不发；RuntimeWarning | `await ws.send_text(...)` |
| 类内写 `rooms[...]`（模块级实例） | TypeError：RoomManager 不可下标 | `self.rooms[...]` |
| `self.rooms[room] = websocket` | 房间被覆盖成单连接 | `self.rooms.setdefault(room, []).append(ws)` |
| `self.rooms.get(room, []).append(ws)` | **静默无效**，房间不出现 | 需要写入时用 `setdefault` |
| `self.disconnect(self, ws)` | TypeError：多传参数 | `self.disconnect(ws)` |
| 房间空了不删 key | `{"xxx": []}` 只增不减；测试断言失败 | `if not self.rooms[room]: del self.rooms[room]` |
| 端点不 `accept` | 客户端握手永远等不到 → 挂死 | 端点第一行 `await websocket.accept()` |
| 先校验失败再不 accept 直接关 | 客户端只有握手失败/onerror，拿不到 1008 | 先 accept，再 `close(code=1008)` |
| `data["type"]` 处理外部消息 | 缺字段 → KeyError，连接断 | `data.get("type")` + else 分支回 error |
| 去掉 `while True` | 函数返回 → 连接被正常关闭，前端 onclose(1000) | 保持循环，直到 WebSocketDisconnect |

---

## 五、上线清单（阶段项目会用）

- [ ] 单 worker → 内存版 ConnectionManager 够用；多 worker/多容器 → Redis Pub/Sub。
- [ ] Nginx：`Upgrade` / `Connection "upgrade"` 头 + 调大 `proxy_read_timeout`。
- [ ] 心跳：ping/pong 探活，清理 TCP 半开连接。
- [ ] token 不放在 URL（日志泄露）→ cookie / 首消息鉴权优先。
- [ ] 断线重连 + 拉历史消息（前端 `onclose` 按 code 决定重连策略，1008 不重连）。
