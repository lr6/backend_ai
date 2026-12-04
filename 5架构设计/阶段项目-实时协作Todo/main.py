"""
第五阶段 · 阶段项目 · Task 1 — main.py
组装 app。

Task 1 只挂 auth 路由和 /users/me；Task 2 挂 lists / todos，Task 3 挂 WebSocket。
业务逻辑一行都不该出现在这里。
"""

from fastapi import Depends, FastAPI

import models
import schemas
from deps import get_current_user
from routers import auth

app = FastAPI(title="Collab Todo API")

app.include_router(auth.router)


@app.get("/users/me", response_model=schemas.UserRead, tags=["users"])
def read_me(current_user: models.User = Depends(get_current_user)):
    return current_user
