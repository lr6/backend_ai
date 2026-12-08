"""
第五阶段 · 阶段项目 · Task 1 — models.py
数据模型：User / TodoList / ListMember / Todo

本项目比前几个阶段的 Todo 多了「协作」：
    一个清单（todo_lists）可以被多个用户共享（list_members），
    清单里的 todo 由成员共同维护；每条 todo 有到期时间 due_at。

四张表的关系：
    users ──< todo_lists         （owner_id：谁创建的清单）
    users ──< list_members >── todo_lists   （多对多：谁在哪个清单里）
    todo_lists ──< todos         （list_id：todo 属于哪个清单）
    users ──< todos              （created_by：谁添加的这条 todo）

User 和 ListMember 已经给好（ListMember 重点看联合主键）。
你要写 TodoList 和 Todo 的剩余部分。

写完后运行: ../../.venv/bin/python models.py
全部通过 = Task 1 的模型部分 ✅（只检查模型定义，不连数据库）
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


# ===== User（已给好，不用改）=====
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str | None] = mapped_column(String(100))
    password_hash: Mapped[str] = mapped_column(String(255))

    # 我拥有的清单（我是 owner）
    owned_lists: Mapped[list["TodoList"]] = relationship(back_populates="owner")
    # 我作为成员加入的清单（ListMember 行）
    memberships: Mapped[list["ListMember"]] = relationship(back_populates="user")


# ===== 清单 =====
class TodoList(Base):
    """
    清单表 todo_lists。

    TODO 1：补全下面这些（id 和 __tablename__ 已给好）
      - title:    Mapped[str] = mapped_column(String(100))
      - owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
      - owner:    Mapped["User"] = relationship(back_populates="owned_lists")
      - members:  Mapped[list["ListMember"]] = relationship(
                      back_populates="list", cascade="all, delete-orphan")
                  —— 删清单时，成员关系一起删
      - todos:    Mapped[list["Todo"]] = relationship(
                      back_populates="list", cascade="all, delete-orphan")
                  —— 删清单时，里面的 todo 一起删

    提示：back_populates 填的是「对面类里那个属性的名字」。
    """
    __tablename__ = "todo_lists"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    owner: Mapped["User"] = relationship(back_populates="owned_lists")

    members: Mapped[list["ListMember"]] = relationship(
        back_populates="list", cascade="all, delete-orphan"
    )

    todos: Mapped[list["Todo"]] = relationship(
        back_populates="list", cascade="all, delete-orphan"
    )

# ===== 清单成员（多对多的关联表，已给好）=====
class ListMember(Base):
    """
    成员关系表 list_members：一行 = 「某用户在某个清单里」。

    重点看联合主键：
        两个外键都写了 primary_key=True → 主键是 (list_id, user_id)
        这保证同一用户在同一清单里只可能有一行。
        （如果给它单独一个 id 主键，还得再加一条 UNIQUE 约束才能达到同样效果）

    joined_at 由数据库在插入时填当前时间（server_default），
    应用层插入这一行时不用手动传。
    """
    __tablename__ = "list_members"
    list_id: Mapped[int] = mapped_column(ForeignKey("todo_lists.id"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    list: Mapped["TodoList"] = relationship(back_populates="members")
    user: Mapped["User"] = relationship(back_populates="memberships")

    # TODO 15：给 user_id 单独建索引
    #   联合主键 (list_id, user_id) 只能加速「先按 list_id 查」；
    #   GET /lists 的查询条件只有 user_id（我参与的所有清单），
    #   用不上这个主键的最左前缀 → 全表扫描。
    #   写法（写在类里，和其它属性同级）：
    #       __table_args__ = (
    #           Index("ix_list_members_user_id", "user_id"),
    #       )
    __table_args__ = (
        Index("ix_list_members_user_id", "user_id"),
    )


# ===== 待办 =====
class Todo(Base):
    """
    待办表 todos。注意它现在属于「清单」，不再直接属于用户。

    TODO 2：补全下面这些（id 和 __tablename__ 已给好）
      - list_id:   Mapped[int] = mapped_column(ForeignKey("todo_lists.id"))
      - title:     Mapped[str] = mapped_column(String(200))
      - done:      Mapped[bool] = mapped_column(default=False)
      - due_at:    Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
                   —— 到期时间为空 = 不提醒；timezone=True 存带时区的时间
      - reminded:  Mapped[bool] = mapped_column(default=False)
                   —— 提醒发过没有。Celery 扫描时用，防止重复推送
      - created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
      - list:      Mapped["TodoList"] = relationship(back_populates="todos")
      - creator:   Mapped["User"] = relationship()
                   —— 单向即可，User 不用反向属性
    """
    __tablename__ = "todos"
    id: Mapped[int] = mapped_column(primary_key=True)

    list_id: Mapped[int] = mapped_column(ForeignKey("todo_lists.id"))
    title: Mapped[str] = mapped_column(String(200))
    done: Mapped[bool] = mapped_column(default=False)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reminded: Mapped[bool] = mapped_column(default=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    list: Mapped["TodoList"] = relationship(back_populates="todos")
    creator: Mapped["User"] = relationship()

    # TODO 16：给 list_id 建索引
    #   PG 不会因为外键自动建索引。
    #   GET /lists/{list_id}/todos 按 list_id 查，没有索引就是全表扫描。
    #   Index("ix_todos_list_id", "list_id")

    # TODO 17：给 Celery 到期扫描建「部分索引」
    #   Task 4 的扫描条件：
    #       done = false AND reminded = false AND due_at <= 现在
    #   大部分 todo 是已完成的，给全部行建索引浪费空间。
    #   部分索引只收「未完成且有 due_at」的行：
    #       Index("ix_todos_due_at_pending", "due_at",
    #             postgresql_where=text("done = false AND due_at IS NOT NULL"))
    #   上面两个 Index 和 TODO 16 一起放进同一个 __table_args__ 元组。
    __table_args__ = (
        Index("ix_todos_list_id", "list_id"),
        Index("ix_todos_due_at_pending", "due_at", postgresql_where=text("done = false and due_at IS NOT NULL"))
    )




# ============================================
# 测试代码，不要修改下面内容
# ============================================
if __name__ == "__main__":
    errors = []

    def check(name, cond, detail=""):
        if cond:
            print(f"✅ {name}")
        else:
            errors.append(f"{name} {detail}")

    tables = Base.metadata.tables
    want_tables = {"users", "todo_lists", "list_members", "todos"}
    missing = want_tables - set(tables)
    for name in sorted(want_tables):
        check(f"表 {name} 已注册", name in tables)

    def cols(name):
        return set(tables[name].columns.keys())

    def fk_map(name):
        return {fk.parent.name: fk.target_fullname for fk in tables[name].foreign_keys}

    # ---------- todo_lists ----------
    if "todo_lists" in tables:
        check("todo_lists 列 = id / title / owner_id",
              cols("todo_lists") == {"id", "title", "owner_id"},
              f"实际 {sorted(cols('todo_lists'))}")
        if "title" in tables["todo_lists"].columns:
            check("todo_lists.title 是 String(100)",
                  getattr(tables["todo_lists"].columns["title"].type, "length", None) == 100,
                  f"实际 {tables['todo_lists'].columns['title'].type!r}")
        check("todo_lists.owner_id → users.id",
              fk_map("todo_lists") == {"owner_id": "users.id"},
              f"实际 {fk_map('todo_lists')}")

    # ---------- list_members ----------
    if "list_members" in tables:
        t = tables["list_members"]
        check("list_members 列 = list_id / user_id / joined_at",
              cols("list_members") == {"list_id", "user_id", "joined_at"},
              f"实际 {sorted(cols('list_members'))}")
        check("list_members 联合主键 = (list_id, user_id)",
              {c.name for c in t.primary_key.columns} == {"list_id", "user_id"}
              and len(t.primary_key.columns) == 2,
              f"实际主键 {[c.name for c in t.primary_key.columns]}")
        check("list_members 两个外键指向正确",
              fk_map("list_members") == {"list_id": "todo_lists.id", "user_id": "users.id"},
              f"实际 {fk_map('list_members')}")
        if "joined_at" in t.columns:
            c = t.columns["joined_at"]
            check("joined_at 非空且有时间默认值",
                  (not c.nullable) and (c.server_default is not None or c.default is not None),
                  f"nullable={c.nullable}, server_default={c.server_default}, default={c.default}")

    # ---------- todos ----------
    if "todos" in tables:
        t = tables["todos"]
        check("todos 列 = id / list_id / title / done / due_at / reminded / created_by",
              cols("todos") == {"id", "list_id", "title", "done", "due_at", "reminded", "created_by"},
              f"实际 {sorted(cols('todos'))}")
        check("todos 外键指向正确",
              fk_map("todos") == {"list_id": "todo_lists.id", "created_by": "users.id"},
              f"实际 {fk_map('todos')}")
        if "due_at" in t.columns:
            c = t.columns["due_at"]
            check("due_at 可空 + 带时区",
                  c.nullable and isinstance(c.type, DateTime) and c.type.timezone is True,
                  f"nullable={c.nullable}, type={c.type!r}")
        if "done" in t.columns:
            c = t.columns["done"]
            check("done 非空且默认 False",
                  (not c.nullable) and c.default is not None and c.default.arg is False,
                  f"nullable={c.nullable}, default={c.default}")
        if "reminded" in t.columns:
            c = t.columns["reminded"]
            check("reminded 非空且默认 False",
                  (not c.nullable) and c.default is not None and c.default.arg is False,
                  f"nullable={c.nullable}, default={c.default}")

    # ---------- 索引（Task 2）----------
    def index_by_name(table, name):
        for ix in table.indexes:
            if ix.name == name:
                return ix
        return None

    if "list_members" in tables:
        t = tables["list_members"]
        ix = index_by_name(t, "ix_list_members_user_id")
        check("list_members 有 user_id 索引",
              ix is not None and [c.name for c in ix.columns] == ["user_id"],
              f"实际索引 {[i.name for i in t.indexes]}")

    if "todos" in tables:
        t = tables["todos"]
        ix = index_by_name(t, "ix_todos_list_id")
        check("todos 有 list_id 索引",
              ix is not None and [c.name for c in ix.columns] == ["list_id"],
              f"实际索引 {[i.name for i in t.indexes]}")

        ix = index_by_name(t, "ix_todos_due_at_pending")
        if ix is None:
            check("todos 有到期部分索引", False, "缺少 ix_todos_due_at_pending")
        else:
            check("到期部分索引按 due_at 建",
                  [c.name for c in ix.columns] == ["due_at"],
                  f"实际列 {[c.name for c in ix.columns]}")
            try:
                where = ix.dialect_options["postgresql"]["where"]
            except Exception:
                where = None
            check("到期部分索引带 WHERE 条件（done = false ...）",
                  where is not None, "缺少 postgresql_where")

    # ---------- relationship 两端镜像 ----------
    # 有表缺失时 mappers 无法配置，跳过这一段（否则会抛 InvalidRequestError）
    if not missing:
        try:
            def rels(cls):
                return set(cls.__mapper__.relationships.keys())

            def bp(cls, rel):
                return cls.__mapper__.relationships[rel].back_populates

            check("User 关系 = owned_lists / memberships",
                  rels(User) == {"owned_lists", "memberships"},
                  f"实际 {rels(User)}")
            check("TodoList 关系 = owner / members / todos",
                  rels(TodoList) == {"owner", "members", "todos"},
                  f"实际 {rels(TodoList)}")
            check("ListMember 关系 = list / user",
                  rels(ListMember) == {"list", "user"},
                  f"实际 {rels(ListMember)}")
            check("Todo 关系 = list / creator",
                  rels(Todo) == {"list", "creator"},
                  f"实际 {rels(Todo)}")

            check("TodoList.owner ↔ User.owned_lists",
                  bp(TodoList, "owner") == "owned_lists" and bp(User, "owned_lists") == "owner")
            check("ListMember.list ↔ TodoList.members",
                  bp(ListMember, "list") == "members" and bp(TodoList, "members") == "list")
            check("ListMember.user ↔ User.memberships",
                  bp(ListMember, "user") == "memberships" and bp(User, "memberships") == "user")
            check("Todo.list ↔ TodoList.todos",
                  bp(Todo, "list") == "todos" and bp(TodoList, "todos") == "list")
        except Exception as e:
            errors.append(f"relationship 检查出错: {type(e).__name__}: {e}")

    print()
    if errors:
        print(f"有 {len(errors)} 个测试没通过：")
        for e in errors:
            print("  " + e)
    else:
        print("🎉 全部通过！Task 1 models.py = ✅")
