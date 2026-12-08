"""
第五阶段 · 阶段项目 · Task 3 — ws.py
WebSocket 连接管理 + 端点

房间 = 清单 id：同一清单的在线成员在一个房间，只收本清单的事件。

路由：/ws/lists/{list_id}?token=<access_token>
（浏览器 WebSocket API 不能带 Authorization 头，所以 token 走查询参数）
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import JWTError
from sqlalchemy import select

import models
import security
from database import SessionLocal

router = APIRouter()


class ConnectionManager:
    """
    rooms: {"10": [ws1, ws2], "11": [ws3]}

    key 统一用字符串：事件从 JSON 里读出来的 list_id 是 int，广播前会 str()。
    """

    def __init__(self):
        self.rooms: dict[str, list[WebSocket]] = {}

    async def connect(self, list_id: str, websocket: WebSocket) -> None:
        """登记一个已经 accept 的连接（accept 由端点负责）。"""
        self.rooms.setdefault(list_id, []).append(websocket)


    def disconnect(self, list_id: str, websocket: WebSocket) -> None:
        """
        TODO 2：移除连接

          1. conns = self.rooms.get(list_id)   ← 用 get，别用 self.rooms[list_id]
          2. conns 存在且 websocket 在里面 → conns.remove(websocket)
          3. 房间空了 → del self.rooms[list_id]
        """
        conns = self.rooms.get(list_id)
        if conns is not None and websocket in conns:
            conns.remove(websocket)
            if not conns:
                del self.rooms[list_id]

    async def broadcast_to_room(self, list_id: str, event: dict) -> None:
        """
        TODO 3：只发给同一房间的连接

          1. for ws in list(self.rooms.get(list_id, [])):   ← list() 拷贝必须
          2. await ws.send_json(event)
          3. 某条连接发送失败（对方已断）→ 从房间移除它，
             别让一条死连接抛出的异常中断整个广播
        """
        for ws in list(self.rooms.get(list_id, [])):
            try:
                await ws.send_json(event)
            except Exception:
                self.disconnect(list_id, ws)


manager = ConnectionManager()


@router.websocket("/ws/lists/{list_id}")
async def list_ws(websocket: WebSocket, list_id: int):
    """
    TODO 4：鉴权 + 成员校验 + 进房间 + 循环读

    步骤：
      1. await websocket.accept()
         —— 先 accept，客户端才能收到关闭码（学习项 26）
      2. token = websocket.query_params.get("token")
         没有 token → await websocket.close(code=1008); return
         try: claims = security.decode_token(token, "access")
         except JWTError: await websocket.close(code=1008); return
      3. 检查是不是成员：
           db = SessionLocal()
           try:
               member = db.scalar(select(models.ListMember).where(
                   models.ListMember.list_id == list_id,
                   models.ListMember.user_id == claims["user_id"],
               ))
           finally:
               db.close()
           不是成员 → await websocket.close(code=1008); return
      4. await manager.connect(str(list_id), websocket)
      5. try:
             while True:
                 data = await websocket.receive_json()
                 if data.get("type") == "ping":
                     await websocket.send_json({"type": "pong"})
         except WebSocketDisconnect:
             manager.disconnect(str(list_id), websocket)

    说明：
      - 关闭码 1008 = policy violation（没权限）
      - 成员校验只查 list_members：行不存在 = 不是成员（或清单不存在），统统拒绝
    """
    await websocket.accept()
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=1008)
        return

    try:
        claims = security.decode_token(token, "access")
    except JWTError:
        await websocket.close(code=1008)
        return

    db = SessionLocal()
    try:
        member = db.scalar(select(models.ListMember).where(
            models.ListMember.list_id == list_id,
            models.ListMember.user_id == claims["user_id"],
        ))
    finally:
        db.close()

    if member is None:
        await websocket.close(code=1008)
        return
    await manager.connect(str(list_id), websocket)

    # 接收数据并回应
    try:
        while True:
            data = await websocket.receive_json()
            if data.get('type') == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(str(list_id), websocket)
