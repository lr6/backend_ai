"""
第五阶段 · 阶段项目 · Task 1 — database.py
数据库基础设施：engine / SessionLocal / Base / get_db

依赖方向：database.py → config.py（不 import models，避免循环引用）
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

import config

engine = create_engine(config.DATABASE_URL, echo=False)

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """所有 ORM 模型的基类，表结构注册到 Base.metadata。"""
    pass


def get_db():
    """
    请求级 Session 依赖（生成器函数）。

    请求进来 → 开 Session
    yield    → 把 Session 交给路由函数
    请求结束 → finally 里 close（成功或异常都归还连接）
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
