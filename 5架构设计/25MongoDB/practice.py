"""
第五阶段 · 学习项 25 MongoDB — 文档模型、motor 驱动 检验练习

前置条件（已经帮你配好）：
  1. Docker 容器 mongo-practice 已启动（mongodb://localhost:27017）
     如果停了，先运行: docker start mongo-practice
  2. motor 已安装到 .venv
  3. 本练习只用 mongo_practice 库，不碰别处数据

每个函数的 TODO 需要你来实现。
写完后运行: .venv/bin/python practice.py
全部通过 = 学习项 25 过关 ✅

============================================
 测试数据（测试块会自动清空集合并灌入）
============================================
 标题          done   owner.user_id/username   tags                  priority
 buy milk      False  1 / alice                 ["shopping"]          1
 write report  False  2 / bob                   ["backend", "work"]   3
 learn mongo   True   1 / alice                 ["backend", "nosql"]  5
 call mom      False  3 / carol                 []                    2
 old task      True   2 / bob                   ["backend"]           （没有 priority 字段）

 motor 工具提醒（不是答案）：
   - 所有数据库操作都是 async，要 await
   - find() 返回游标：await cursor.to_list(length=100)，或 async for
   - 修改字段必须用操作符 $set / $push / $pull / $inc
"""

import asyncio
import copy

from motor.motor_asyncio import AsyncIOMotorClient

URI = "mongodb://localhost:27017"
DB_NAME = "mongo_practice"


# ============================================
# 已提供：连接 + 测试数据（不要改）
# ============================================
SEED_TODOS = [
    {"title": "buy milk",     "done": False, "owner": {"user_id": 1, "username": "alice"}, "tags": ["shopping"],         "priority": 1},
    {"title": "write report", "done": False, "owner": {"user_id": 2, "username": "bob"},   "tags": ["backend", "work"],  "priority": 3},
    {"title": "learn mongo",  "done": True,  "owner": {"user_id": 1, "username": "alice"}, "tags": ["backend", "nosql"], "priority": 5},
    {"title": "call mom",     "done": False, "owner": {"user_id": 3, "username": "carol"}, "tags": [],                   "priority": 2},
    {"title": "old task",     "done": True,  "owner": {"user_id": 2, "username": "bob"},   "tags": ["backend"]},
]


def make_client() -> AsyncIOMotorClient:
    return AsyncIOMotorClient(URI, serverSelectionTimeoutMS=3000)


async def reset_todos(db) -> None:
    """清空 todos 集合并灌入 SEED_TODOS。"""
    await db["todos"].drop()
    await db["todos"].insert_many(copy.deepcopy(SEED_TODOS))


# ===== 练习 1：插入 =====
async def insert_todo(todos, title, done=False):
    """
    往 todos 集合插入一条只含 title 和 done 两个字段的文档，
    返回新文档 _id 的字符串形式。
    例如: insert_todo(todos, "new task") -> "6759..."（24 位十六进制字符串）
    提示: inserted_id 是 ObjectId 对象，不是字符串。
    """
    # 第 1 步：插入文档，接住「结果对象」
    result = await todos.insert_one({"title": title, "done": done})
    # 第 2 步：新文档的 id 在结果对象的 inserted_id 属性上，转成字符串
    return str(result.inserted_id)


# ===== 练习 2：查一条 =====
async def find_todo(todos, title):
    """
    按 title 精确查一条，返回整个文档（dict）；找不到返回 None。
    例如: find_todo(todos, "buy milk") -> {...}
          find_todo(todos, "nope")    -> None
    """
    return await todos.find_one({"title": title})


# ===== 练习 3：查多条 =====
async def list_pending_titles(todos):
    """
    查所有 done=False 的 Todo，按 title 升序，只返回标题列表（list[str]）。
    例如: 用测试数据跑 -> ["buy milk", "call mom", "write report"]
    提示: find() 返回游标，不是列表。
    """
    cursor = todos.find({"done": False}).sort("title", 1)
    docs = await cursor.to_list(length=100)
    return [doc["title"] for doc in docs]
    


# ===== 练习 4：查询操作符 =====
async def titles_with_tag(todos, tag):
    """
    tags 数组里包含 tag 的所有 Todo 标题，按 title 升序。
    例如: titles_with_tag(todos, "backend") -> ["learn mongo", "old task", "write report"]
    提示: 数组查询直接写元素值，不需要 $in。
    """
    cursor = todos.find({"tags": tag}).sort("title", 1)
    docs = await cursor.to_list(length=100)
    return [doc["title"] for doc in docs]


async def titles_by_username(todos, username):
    """
    按嵌入文档里的 owner.username 查，返回标题列表（按 title 升序）。
    例如: titles_by_username(todos, "alice") -> ["buy milk", "learn mongo"]
    提示: 嵌套字段用「点路径」字符串。
    """
    cursor = todos.find({"owner.username": username}).sort("title", 1)
    docs = await cursor.to_list(length=100)
    return [doc["title"] for doc in docs]


async def titles_priority_at_least(todos, n):
    """
    查 priority >= n 的 Todo 标题（按 title 升序）。
    例如: titles_priority_at_least(todos, 3) -> ["learn mongo", "write report"]
    """
    cursor = todos.find({"priority": {"$gte": n}}).sort("title", 1)
    docs = await cursor.to_list(length=100)
    return [doc["title"] for doc in docs]


async def titles_without_priority(todos):
    """
    查完全没有 priority 字段的 Todo 标题（按 title 升序）。
    例如: -> ["old task"]
    """
    cursor = todos.find({"priority": {"$exists": False}}).sort("title", 1)
    docs = await cursor.to_list(length=100)
    return [doc["title"] for doc in docs]


# ===== 练习 5：更新操作符 =====
async def mark_done(todos, title):
    """
    把指定 title 的 Todo 的 done 改成 True（只改 done 字段），返回 modified_count。
    例如: mark_done(todos, "buy milk") -> 1
    ⚠️ 改完 title / tags / owner 必须原样保留。
    """
    result = await todos.update_one({"title": title}, {"$set": {"done": True}})
    return result.modified_count


async def add_tag(todos, title, tag):
    """
    往指定 Todo 的 tags 数组末尾追加一个 tag，返回 modified_count。
    例如: buy milk 的 tags 是 ["shopping"]，追加 "food" 后变成 ["shopping", "food"]，返回 1
    """
    result = await todos.update_one({"title": title}, {"$push": {"tags": tag}})
    return result.modified_count


async def remove_tag(todos, title, tag):
    """
    从指定 Todo 的 tags 数组里删掉一个 tag，返回 modified_count。
    例如: 对 tags=["shopping", "food"] 删 "shopping" -> tags 变成 ["food"]
    """
    result = await todos.update_one({"title": title}, {"$pull": {"tags": tag}})
    return result.modified_count


async def boost_priority(todos, title, amount):
    """
    把指定 Todo 的 priority 增加 amount（数值自增），返回 modified_count。
    例如: boost_priority(todos, "write report", 2) -> priority 从 3 变成 5
    """
    result = await todos.update_one({"title": title}, {"$inc": {"priority": amount}})
    return result.modified_count


# ===== 练习 6：删除与计数 =====
async def delete_finished(todos):
    """
    删掉所有 done=True 的 Todo，返回 deleted_count。
    例如: 用测试数据跑 -> 2
    """
    result = await todos.delete_many({"done": True})
    return result.deleted_count


async def count_pending(todos):
    """
    数 done=False 的 Todo 有几条。
    例如: 用测试数据跑 -> 3
    """
    return await todos.count_documents({"done": False})


# ===== 练习 7：reference 建模（应用层 JOIN） =====
async def add_comment(comments, todo_id, author, text):
    """
    往 comments 集合插一条评论文档（字段: todo_id, author, text），
    返回评论 _id 的字符串形式。
    例如: add_comment(comments, 某个todo的_id, "alice", "first!") -> "6759..."
    说明: todo_id 原样存进去（就是 todo 文档里的 _id 对象）—— 这是 reference 建模。
    """
    result = await comments.insert_one({"todo_id": todo_id, "author": author, "text": text})
    return str(result.inserted_id)


async def todo_with_comments(todos, comments, title):
    """
    按 title 查 Todo，再把它所有评论挂到返回 dict 的 "comments" 键上（应用层 JOIN）。
    返回: 原文档的所有字段 + "comments": [评论1, 评论2, ...]；Todo 不存在返回 None。
    例如: todo_with_comments(...) -> {"_id": ..., "title": "buy milk", ..., "comments": [...]}
    提示: 两次 find，第二次的条件是 {"todo_id": 刚查到的 _id}。
    """
    todo = await todos.find_one({"title": title})
    if todo is None:
        return None
    cursor = comments.find({"todo_id": todo["_id"]})
    todo["comments"] = await cursor.to_list(length=None)
    return todo


# ===== 练习 8：聚合管道 =====
async def done_stats(todos):
    """
    按 done 分组计数，返回 {"done": 已完成数, "pending": 未完成数}。
    例如: 用测试数据跑 -> {"done": 2, "pending": 3}
    提示: 用 collection.aggregate(pipeline)，pipeline 是列表；
          $group 的 _id 用来指定「按什么分组」。
    """
    pipeline = [{"$group": {"_id": "$done", "count": {"$sum": 1}}}]
    rows = await todos.aggregate(pipeline).to_list(length=None)
    stats = {"done": 0, "pending": 0}
    for row in rows:
        if row["_id"] is True:
            stats["done"] = row["count"]
        elif row["_id"] is False:
            stats["pending"] = row["count"]
    return stats


# ============================================
# 测试代码，不要修改下面内容
# ============================================
def check(errors, label, ok, expected=None, actual=None):
    if not ok:
        errors.append(f"{label}: 期望 {expected!r}，实际 {actual!r}")


async def main():
    errors = []
    client = make_client()
    db = client[DB_NAME]

    # ---------- 练习 1 ----------
    await reset_todos(db)
    new_id = await insert_todo(db["todos"], "new task")
    check(errors, "练习1 返回字符串", isinstance(new_id, str), "str", type(new_id).__name__)
    is_hex = False
    if isinstance(new_id, str):
        try:
            int(new_id, 16)
            is_hex = len(new_id) == 24
        except ValueError:
            is_hex = False
    check(errors, "练习1 id 是 24 位十六进制", is_hex, "24 位 hex 字符串", new_id)
    doc = await db["todos"].find_one({"title": "new task"})
    check(errors, "练习1 文档能查回来", doc is not None, "查到", "查不到")
    if doc:
        check(errors, "练习1 done 默认 False", doc.get("done") is False, False, doc.get("done"))

    # ---------- 练习 2 ----------
    await reset_todos(db)
    doc = await find_todo(db["todos"], "buy milk")
    check(errors, "练习2 查到的是完整文档", isinstance(doc, dict) and doc.get("title") == "buy milk",
          "含 title=buy milk 的文档", doc)
    check(errors, "练习2 查不到返回 None",
          (await find_todo(db["todos"], "no such todo")) is None, None, "不是 None")

    # ---------- 练习 3 ----------
    await reset_todos(db)
    titles = await list_pending_titles(db["todos"])
    check(errors, "练习3 返回 list", isinstance(titles, list), list, type(titles).__name__)
    check(errors, "练习3 未完成标题升序", titles == ["buy milk", "call mom", "write report"],
          ["buy milk", "call mom", "write report"], titles)

    # ---------- 练习 4 ----------
    await reset_todos(db)
    got = await titles_with_tag(db["todos"], "backend")
    check(errors, "练习4 tags 包含 backend", got == ["learn mongo", "old task", "write report"],
          ["learn mongo", "old task", "write report"], got)
    got = await titles_by_username(db["todos"], "alice")
    check(errors, "练习4 嵌套字段 owner.username", got == ["buy milk", "learn mongo"],
          ["buy milk", "learn mongo"], got)
    got = await titles_priority_at_least(db["todos"], 3)
    check(errors, "练习4 priority >= 3", got == ["learn mongo", "write report"],
          ["learn mongo", "write report"], got)
    got = await titles_without_priority(db["todos"])
    check(errors, "练习4 没有 priority 字段", got == ["old task"], ["old task"], got)

    # ---------- 练习 5 ----------
    await reset_todos(db)
    n = await mark_done(db["todos"], "buy milk")
    check(errors, "练习5 mark_done 返回 1", n == 1, 1, n)
    doc = await db["todos"].find_one({"title": "buy milk"})
    check(errors, "练习5 done 变成 True", doc is not None and doc.get("done") is True, True, doc and doc.get("done"))
    check(errors, "练习5 其他字段没被清掉", doc is not None and doc.get("tags") == ["shopping"],
          ["shopping"], doc and doc.get("tags"))

    n = await add_tag(db["todos"], "buy milk", "food")
    check(errors, "练习5 add_tag 返回 1", n == 1, 1, n)
    doc = await db["todos"].find_one({"title": "buy milk"})
    check(errors, "练习5 add_tag 追加到末尾", doc is not None and doc.get("tags") == ["shopping", "food"],
          ["shopping", "food"], doc and doc.get("tags"))

    n = await remove_tag(db["todos"], "buy milk", "shopping")
    check(errors, "练习5 remove_tag 返回 1", n == 1, 1, n)
    doc = await db["todos"].find_one({"title": "buy milk"})
    check(errors, "练习5 remove_tag 只删指定元素", doc is not None and doc.get("tags") == ["food"],
          ["food"], doc and doc.get("tags"))

    n = await boost_priority(db["todos"], "write report", 2)
    check(errors, "练习5 boost_priority 返回 1", n == 1, 1, n)
    doc = await db["todos"].find_one({"title": "write report"})
    check(errors, "练习5 boost_priority 3+2=5", doc is not None and doc.get("priority") == 5,
          5, doc and doc.get("priority"))

    # ---------- 练习 6 ----------
    await reset_todos(db)
    n = await delete_finished(db["todos"])
    check(errors, "练习6 delete_finished 返回 2", n == 2, 2, n)
    left = await db["todos"].count_documents({})
    check(errors, "练习6 删完剩 3 条", left == 3, 3, left)
    n = await count_pending(db["todos"])
    check(errors, "练习6 count_pending 返回 3", n == 3, 3, n)

    # ---------- 练习 7 ----------
    await reset_todos(db)
    await db["comments"].drop()
    comments = db["comments"]
    buy_milk = await db["todos"].find_one({"title": "buy milk"})
    call_mom = await db["todos"].find_one({"title": "call mom"})
    cid = await add_comment(comments, buy_milk["_id"], "alice", "first!")
    check(errors, "练习7 返回评论 id 字符串", isinstance(cid, str) and len(cid) == 24,
          "24 位字符串", cid)
    await add_comment(comments, buy_milk["_id"], "bob", "me too")
    await add_comment(comments, call_mom["_id"], "carol", "irrelevant")
    result = await todo_with_comments(db["todos"], comments, "buy milk")
    check(errors, "练习7 返回 dict", isinstance(result, dict), dict, type(result).__name__)
    if isinstance(result, dict):
        cs = result.get("comments")
        check(errors, "练习7 挂上本 todo 的 2 条评论",
              isinstance(cs, list) and len(cs) == 2, 2, cs if not isinstance(cs, list) else len(cs))
        if isinstance(cs, list):
            authors = sorted(c.get("author") for c in cs if isinstance(c, dict))
            check(errors, "练习7 没混进别人的评论", authors == ["alice", "bob"],
                  ["alice", "bob"], authors)
        check(errors, "练习7 保留 todo 原有字段", result.get("title") == "buy milk",
              "buy milk", result.get("title"))
    check(errors, "练习7 todo 不存在返回 None",
          (await todo_with_comments(db["todos"], comments, "nope")) is None, None, "不是 None")

    # ---------- 练习 8 ----------
    await reset_todos(db)
    stats = await done_stats(db["todos"])
    check(errors, "练习8 返回 dict", isinstance(stats, dict), dict, type(stats).__name__)
    check(errors, "练习8 分组计数", stats == {"done": 2, "pending": 3},
          {"done": 2, "pending": 3}, stats)

    client.close()

    if errors:
        print(f"有 {len(errors)} 个测试没通过：")
        for e in errors:
            print("  ❌ " + e)
    else:
        print("🎉 全部通过！学习项 25 MongoDB = ✅")


if __name__ == "__main__":
    asyncio.run(main())
