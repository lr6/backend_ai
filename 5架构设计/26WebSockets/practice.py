"""
第五阶段 · 26 WebSockets — 检验练习

每个练习的 TODO 需要你来实现。
写完后运行: python practice.py
全部通过 = 26 WebSockets 过关 ✅

测试用 TestClient 模拟客户端：
    with client.websocket_connect("/ws/xxx") as ws:
        ws.send_text("hi")
        ws.receive_text()
"""
import signal

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()


# ===== 练习 1：echo 服务 =====
@app.websocket("/ws/echo")
async def echo(websocket: WebSocket):
    """
    原样回显。
    - 必须先 accept 才能收发
    - 循环：收到 "hi" → 回 "echo: hi"，可以连续收发多次
    - 客户端断开时捕获 WebSocketDisconnect，安静退出（不是错误）
    示例: 客户端发 "hi" → 收到 "echo: hi"
    """
    await websocket.accept()
    try:
        while True:
            msg = await websocket.receive_text()
            await websocket.send_text(f"echo: {msg}")
    except WebSocketDisconnect:
        print("client disconnected")


# ===== 练习 2：连接管理 ConnectionManager =====
class ConnectionManager:
    """所有活跃连接统一登记在 self.active（list[WebSocket]）"""

    def __init__(self):
        self.active = []

    async def connect(self, websocket: WebSocket):
        """完成握手（accept）并把连接登记进 self.active"""
        await websocket.accept()
        self.active.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """把连接从 self.active 移除"""
        self.active.remove(websocket)

    async def broadcast(self, message: str):
        """给 self.active 里每个连接发 message（包括发送者自己）"""
        for conn in list(self.active):
            await conn.send_text(message)


manager = ConnectionManager()


@app.websocket("/ws/chat")
async def chat(websocket: WebSocket):
    """
    多人聊天室：任意一个人发一句话，所有人都收到（含自己）。
    流程：connect → 循环 receive → broadcast → 断开时 disconnect
    示例: a 发 "everyone" → a 和 b 都收到 "everyone"
    """
    await manager.connect(websocket)
    try:
        while True:
            msg = await websocket.receive_text()
            await manager.broadcast(msg)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        print("websocket disconnected")
    


# ===== 练习 3：房间 =====
class RoomManager(ConnectionManager):
    """
    在 ConnectionManager 基础上加房间：
    self.rooms: dict[str, list[WebSocket]]，key 是房间名。
    """

    def __init__(self):
        super().__init__()
        self.rooms: dict[str, list[WebSocket]] = {}

    async def join(self, room: str, websocket: WebSocket):
        """先 await self.connect(websocket) 登记全局，再加进 rooms[room]"""
        await self.connect(websocket)
        self.rooms.setdefault(room, []).append(websocket)

    def leave(self, room: str, websocket: WebSocket):
        """从房间移除；房间空了要删掉这个 key；最后从 active 移除"""
        self.rooms[room].remove(websocket)
        if not self.rooms[room]:
            del self.rooms[room]
        self.disconnect(websocket)

    async def broadcast_to_room(self, room: str, message: str):
        """只发给 rooms[room] 里的连接（别的房间收不到）"""
        for ws in list(self.rooms.get(room, [])):
            await ws.send_text(message)


rooms = RoomManager()


@app.websocket("/ws/room/{room}")
async def room_chat(websocket: WebSocket, room: str):
    """
    房间聊天：只广播给同一房间的人。
    流程：join → 循环 receive → broadcast_to_room → 断开时 leave
    """
    await rooms.join(room, websocket)
    try:
        while True:
            message = await websocket.receive_text()
            await rooms.broadcast_to_room(room, message)
    except WebSocketDisconnect:
        rooms.leave(room, websocket)


# ===== 练习 4：JSON 事件协议 =====
@app.websocket("/ws/events")
async def events(websocket: WebSocket):
    """
    像 socket.io 那样按 type 路由事件（收 JSON、回 JSON）：
    - {"type": "ping"}                → {"type": "pong"}
    - {"type": "echo", "text": "..."} → {"type": "echo", "text": "<原样>"}
    - 其它 type                       → {"type": "error", "message": "unknown type"}
    用 receive_json / send_json。
    """
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            kind = data.get("type")
            if kind == "ping":
                await websocket.send_json({"type": "pong"})
            elif kind == "echo":
                await websocket.send_json({"type": "echo", "text": data.get("text")})
            else:
                await websocket.send_json({"type": "error", "message": "unknown type"})
    except WebSocketDisconnect:
        pass


# ===== 练习 5：WebSocket 鉴权 =====
@app.websocket("/ws/private")
async def private(websocket: WebSocket):
    """
    token 从查询参数拿：/ws/private?token=secret123
    - 先 accept（这样关闭码才能传给客户端）
    - token 不是 "secret123"（含缺失）→ await websocket.close(code=1008)，然后 return
    - 正确 → 先发 "welcome"，之后回显为 "private: <msg>"
    示例: token 错 → 客户端收到连接关闭，code=1008
    """
    await websocket.accept()
    if websocket.query_params.get("token") != "secret123":
        await websocket.close(code=1008)
        return
    await websocket.send_text("welcome")
    try:
        while True:
            msg = await websocket.receive_text()
            await websocket.send_text(f"private: {msg}")
    except WebSocketDisconnect:
        pass


# ===== 练习 6：HTTP → WebSocket 主动推送 =====
# 场景：后台任务完成了，服务器主动通知在线客户端（不走轮询）
notifier = ConnectionManager()


class NotifyBody(BaseModel):
    message: str


@app.websocket("/ws/notify")
async def notify_ws(websocket: WebSocket):
    """
    客户端连上来后什么都不用发，只是挂着等推送。
    流程：connect → 循环 receive_text（只为感知断开）→ 断开时 disconnect
    """
    await notifier.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        notifier.disconnect(websocket)


@app.post("/notify")
async def notify(body: NotifyBody):
    """
    HTTP 接口触发推送：把 body.message 广播给所有 /ws/notify 客户端，
    返回 {"sent": <当前在线连接数>}。
    """
    await notifier.broadcast(body.message)
    return {"sent": len(notifier.active)}


# ============================================
# 测试代码，不要修改下面内容
# ============================================
if __name__ == "__main__":
    errors = []
    client = TestClient(app)

    def _timeout(signum, frame):
        raise TimeoutError("5 秒没响应（端点没 accept、没回消息，或进入了死循环）")

    signal.signal(signal.SIGALRM, _timeout)

    def check(name, fn):
        signal.alarm(5)
        try:
            fn()
            print(f"✅ {name}")
        except Exception as e:
            errors.append(f"❌ {name}: {type(e).__name__}: {e}")
        finally:
            signal.alarm(0)

    # ---- 练习 1 ----
    def t1_echo_once():
        with client.websocket_connect("/ws/echo") as ws:
            ws.send_text("hi")
            assert ws.receive_text() == "echo: hi"

    def t1_echo_multiple():
        with client.websocket_connect("/ws/echo") as ws:
            for msg in ["a", "b", "c"]:
                ws.send_text(msg)
                assert ws.receive_text() == f"echo: {msg}"

    def t1_still_alive_after_disconnect():
        with client.websocket_connect("/ws/echo") as ws:
            ws.send_text("x")
            ws.receive_text()
        with client.websocket_connect("/ws/echo") as ws:
            ws.send_text("y")
            assert ws.receive_text() == "echo: y"

    # ---- 练习 2 ----
    def t2_broadcast_single():
        with client.websocket_connect("/ws/chat") as ws:
            ws.send_text("hello")
            assert ws.receive_text() == "hello"

    def t2_broadcast_two_clients():
        with client.websocket_connect("/ws/chat") as a, \
             client.websocket_connect("/ws/chat") as b:
            a.send_text("everyone")
            assert a.receive_text() == "everyone"
            assert b.receive_text() == "everyone"

    def t2_disconnect_cleanup():
        with client.websocket_connect("/ws/chat") as a:
            assert len(manager.active) == 1
        assert manager.active == []

    def t2_survivor_after_disconnect():
        with client.websocket_connect("/ws/chat") as a:
            with client.websocket_connect("/ws/chat") as b:
                a.send_text("still here")
                assert a.receive_text() == "still here"
                assert b.receive_text() == "still here"
            a.send_text("alone")
            assert a.receive_text() == "alone"

    # ---- 练习 3 ----
    def t3_room_broadcast():
        with client.websocket_connect("/ws/room/red") as a, \
             client.websocket_connect("/ws/room/red") as b:
            a.send_text("hi red")
            assert a.receive_text() == "hi red"
            assert b.receive_text() == "hi red"

    def t3_room_isolation():
        with client.websocket_connect("/ws/room/red") as a, \
             client.websocket_connect("/ws/room/blue") as b:
            a.send_text("for red")
            assert a.receive_text() == "for red"
            # b 的队列里不该有 "for red"：先发先收，收到的第一条必须是自己的
            b.send_text("for blue")
            assert b.receive_text() == "for blue"

    def t3_room_cleanup():
        with client.websocket_connect("/ws/room/temp") as ws:
            assert len(rooms.rooms["temp"]) == 1
        assert "temp" not in rooms.rooms
        assert rooms.active == []

    # ---- 练习 4 ----
    def t4_ping_pong():
        with client.websocket_connect("/ws/events") as ws:
            ws.send_json({"type": "ping"})
            assert ws.receive_json() == {"type": "pong"}

    def t4_echo_event():
        with client.websocket_connect("/ws/events") as ws:
            ws.send_json({"type": "echo", "text": "你好"})
            assert ws.receive_json() == {"type": "echo", "text": "你好"}

    def t4_unknown_type():
        with client.websocket_connect("/ws/events") as ws:
            ws.send_json({"type": "dance"})
            assert ws.receive_json() == {"type": "error", "message": "unknown type"}

    # ---- 练习 5 ----
    def t5_wrong_token_rejected():
        try:
            with client.websocket_connect("/ws/private?token=bad") as ws:
                ws.receive_text()
            assert False, "应该被拒绝但连接正常"
        except WebSocketDisconnect as e:
            assert e.code == 1008, f"期望 code=1008，实际 {e.code}"

    def t5_missing_token_rejected():
        try:
            with client.websocket_connect("/ws/private") as ws:
                ws.receive_text()
            assert False, "应该被拒绝但连接正常"
        except WebSocketDisconnect as e:
            assert e.code == 1008, f"期望 code=1008，实际 {e.code}"

    def t5_good_token():
        with client.websocket_connect("/ws/private?token=secret123") as ws:
            assert ws.receive_text() == "welcome"
            ws.send_text("hi")
            assert ws.receive_text() == "private: hi"

    # ---- 练习 6 ----
    def t6_http_push_once():
        with client.websocket_connect("/ws/notify") as ws:
            r = client.post("/notify", json={"message": "task done"})
            assert r.status_code == 200
            assert r.json() == {"sent": 1}
            assert ws.receive_text() == "task done"

    def t6_http_push_two():
        with client.websocket_connect("/ws/notify") as a, \
             client.websocket_connect("/ws/notify") as b:
            r = client.post("/notify", json={"message": "broadcast"})
            assert r.json() == {"sent": 2}
            assert a.receive_text() == "broadcast"
            assert b.receive_text() == "broadcast"

    check("练习1 · 单次 echo", t1_echo_once)
    check("练习1 · 连续多次 echo", t1_echo_multiple)
    check("练习1 · 上一个断开后新连接仍可用", t1_still_alive_after_disconnect)
    check("练习2 · 单客户端广播", t2_broadcast_single)
    check("练习2 · 两个客户端都收到", t2_broadcast_two_clients)
    check("练习2 · 断开后从 active 移除", t2_disconnect_cleanup)
    check("练习2 · 退出一人后剩余连接可用", t2_survivor_after_disconnect)
    check("练习3 · 同房间广播", t3_room_broadcast)
    check("练习3 · 房间隔离", t3_room_isolation)
    check("练习3 · 离开房间后清理", t3_room_cleanup)
    check("练习4 · ping → pong", t4_ping_pong)
    check("练习4 · echo 事件", t4_echo_event)
    check("练习4 · 未知类型回 error", t4_unknown_type)
    check("练习5 · 错误 token 1008 拒绝", t5_wrong_token_rejected)
    check("练习5 · 缺少 token 1008 拒绝", t5_missing_token_rejected)
    check("练习5 · 正确 token 放行", t5_good_token)
    check("练习6 · HTTP POST 推给 1 个客户端", t6_http_push_once)
    check("练习6 · HTTP POST 广播给 2 个客户端", t6_http_push_two)

    if errors:
        print(f"\n有 {len(errors)} 个测试没通过：")
        for e in errors:
            print("  " + e)
    else:
        print("\n🎉 全部通过！26 WebSockets = ✅")
