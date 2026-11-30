# 学习项 25 MongoDB — 笔记

> 日期：2026-11-30 ｜ 阶段：第五阶段 · 架构与系统设计
> 环境：Docker `mongo:7`（容器 `mongo-practice`，`localhost:27017`，命名卷 `mongo_practice_data`）+ motor 3.7.1 / pymongo 4.20.2
> 练习：`5架构设计/25MongoDB/practice.py`（8 个练习、31 项断言全绿）

---

## 一、知识点讲解

### 1. 文档模型 vs 关系模型

MongoDB 里一条数据是一个 **document（文档）**，本质是一个 JSON 对象（底层 BSON，多了日期、二进制等类型），放在 **collection（集合）** 里。集合 ≈ 表，但只是「一类文档放一起」，**不预定义结构**。

```json
{
  "_id": ObjectId("6759a1f2c3d4e5f6a7b8c9d0"),
  "title": "写 MongoDB 练习",
  "done": false,
  "tags": ["backend", "nosql"],
  "owner": { "user_id": 42, "username": "zhibo" }
}
```

| | PostgreSQL | MongoDB |
|---|---|---|
| 一条数据 | 表里一行，扁平 | 文档，**可嵌套、可数组** |
| 结构 | 建表时定义死 | 每个文档**自己带自己的形状** |
| 关联 | 外键 + JOIN | 直接塞进文档（embed）或只存 id（reference） |
| 主键 | 自己声明 `id` | 不写 `_id` 自动生成 `ObjectId` |

- `_id`：不写自动生成 `ObjectId`；手动指定则用它，重复会报重复键错误。
- 前端类比：PG 像把 Vue 组件的 props 对象**拍平**成多张表用 id 关联；Mongo 像把**对象树整个存下来**。

### 2. 什么时候用 MongoDB

NoSQL 不是「更先进的 SQL」，是不同取舍：

| | PostgreSQL | MongoDB |
|---|---|---|
| 结构 | 强 schema | 灵活，文档间可不同 |
| 关系 | JOIN 一等公民 | 无 JOIN，靠建模 |
| 事务 | 强 ACID | 支持但跨文档代价高，设计上不依赖 |
| 扩展 | 纵向为主 | 天生分片水平扩展 |
| 适合的读 | 各种角度查 | 按「一个完整对象」整块取 |

**该用的信号**：数据天然是文档/树（CMS 文章、聊天消息、设备上报）；schema 未稳定；海量只追加按时间查（日志）；服务「整对象吐给前端」。
**不该用的信号**：钱/库存/强一致；大量多对多、复杂 JOIN、报表；查询模式天天变。

> Todo 项目本质是关系化数据，PG 更合适。学 Mongo 的目的：拿到需求能判断该选谁（面试/系统设计必考）。

### 3. embed vs reference（本章核心）

第一原则：

> **经常一起读的数据，存在一起。**（Data that is accessed together should be stored together.）

一个业务上完整的东西 = 一个文档，叫 **aggregate（聚合体）**。SQL 拆开是为了每份只存一份；Mongo 合起来是为了「怎么读就怎么存」。

| 倾向 **embed** | 倾向 **reference** |
|---|---|
| 一对一 / 一对少量 | 一对无限多（评论、日志、粉丝） |
| 永远一起读 | 会单独分页查、单独删改 |
| 更新很少，或本就该快照 | 频繁更新的大对象 |
| 从属于父文档 | 被多方共享的实体（user） |

**冗余的代价与三策略**（用户名嵌在 todo 里的例子）：

| 做法 | 读 | 写 | 场景 |
|---|---|---|---|
| ① 冗余 + 写时同步（`update_many`） | 最快 | 贵，跨文档默认非原子 | 读频繁、改动少 |
| ② 只存 `user_id`，读时二次查询 | 多一次往返 | 简单 | 就是手动 JOIN |
| ③ 容忍旧值（快照） | 最快 | 不改 | 订单地址/价格**本来就该是旧的** |

判断标准：**这份数据变了以后，旧副本是「错的」还是「本来就该是快照」？**

### 4. motor 驱动

`motor` = `pymongo`（官方同步驱动）的异步封装。FastAPI 异步项目一律用 motor。

```python
from motor.motor_asyncio import AsyncIOMotorClient

client = AsyncIOMotorClient("mongodb://localhost:27017")  # 建对象不真连
db     = client["todo_practice"]
todos  = db["todos"]
```

前端类比：像全局 axios 实例，应用启动建一次、复用。

### 5. CRUD 与操作符

```python
result = await todos.insert_one({"title": "x", "done": False})
str(result.inserted_id)          # ObjectId → 24 位 hex 字符串

doc = await todos.find_one({"title": "x"})     # dict 或 None

cursor = todos.find({"done": False}).sort("title", 1)   # 构造查询，未执行
docs = await cursor.to_list(length=100)                  # 才真正取数据

await todos.update_one({"title": "x"}, {"$set": {"done": True}})  # .modified_count
await todos.delete_many({"done": True})                            # .deleted_count
await todos.count_documents({"done": False})                       # int
```

**查询操作符**（filter 就是嵌套 dict）：

```python
{"tags": "backend"}                    # 数组包含某元素（直接写值）
{"owner.username": "zhibo"}            # 嵌套字段用点路径
{"done": False, "tags": "backend"}     # 多条件并列 = AND
{"priority": {"$gte": 3}}              # $gt $gte $lt $lte $ne $in
{"priority": {"$exists": False}}       # 字段缺失（文档结构不固定时很有用）
```

**更新操作符**（必须用，否则整文档替换）：

| 操作符 | 作用 |
|---|---|
| `$set` | 改/加指定字段，其他字段不动 |
| `$push` / `$pull` | 数组末尾追加 / 按值删除 |
| `$inc` | 数值增减 |

⚠️ `update_one(filter, {"done": True})` 不带 `$set` 会用该 dict **替换整个文档**，只剩 `done` 和 `_id` —— 生产最常见事故。
`modified_count`：匹配到但值没变 → 0。

### 6. 聚合管道

pipeline = **一串阶段**，一个 dict 干一件事，按顺序执行，上一个的输出是下一个的输入：

```python
pipeline = [
    {"$match": {"done": False}},                                  # 过滤（= 管道里的 find）
    {"$group": {"_id": "$owner.username", "count": {"$sum": 1}}}, # 分组计数
]
rows = await todos.aggregate(pipeline).to_list(length=None)
```

`$group` 规则只有两条：
1. **`_id` = 分组依据，一个表达式**。`"$done"` 带 `$` = 取字段值；不带 `$` = 字符串字面量。它**不是**文档的 `_id`，只是沿用了这个名字。
2. **其他 key 必须是累加器**（`$sum` / `$avg` / `$max`……），不是字段名。

- 一个 `$group` 只能有一个分组键；按多个字段分组要合成复合 key：`"_id": {"done": "$done", "username": "$owner.username"}`。
- 输出是「每组一个小文档」，`_id` = 该组的值：`[{'_id': True, 'count': 2}, {'_id': False, 'count': 3}]`。
- **先 `$match` 后 `$group`**：进分组的文档更少；且分组后原字段消失，再按原字段过滤就没得滤。

类比：
- JS 链式：`todos.filter(...).reduce(...)` ≈ `$match` → `$group`
- Excel 透视表：筛选 → 行标签（`_id`）→ 值（`count`）

### 7. 索引（衔接学习项 24）

- 数组字段查询（`{"tags": ...}`）需要建 **multikey 索引**，否则全集合扫描 —— 和 SQL「没索引 = Seq Scan」同思路。
- `_id` 自带索引。
- 应用层 JOIN 时，被引用的字段（如 `comments.todo_id`）要建索引，否则每次拼装都是全表扫描。

---

## 二、练习 ↔ 知识点映射

| 练习 | 函数 | 对应知识点 |
|---|---|---|
| 1 | `insert_todo` | `insert_one`、结果对象 `.inserted_id`、ObjectId→str |
| 2 | `find_todo` | `find_one` 返回 dict / None |
| 3 | `list_pending_titles` | `find` 游标、`.sort()`、`to_list`、列表推导 |
| 4 | `titles_with_tag` / `titles_by_username` / `titles_priority_at_least` / `titles_without_priority` | 查询操作符：数组相等、点路径、`$gte`、`$exists` |
| 5 | `mark_done` / `add_tag` / `remove_tag` / `boost_priority` | 更新操作符 `$set` / `$push` / `$pull` / `$inc`；`modified_count` |
| 6 | `delete_finished` / `count_pending` | `delete_many`、`count_documents` |
| 7 | `add_comment` / `todo_with_comments` | reference 建模、应用层 JOIN、ObjectId 类型一致 |
| 8 | `done_stats` | 聚合管道 `$group` + `$sum` |

---

## 三、练习纠错全记录

### 3.1 探底两题全「不知道」

- Q1（文档长什么样）、Q2（何时选 Mongo）都答「不知道」→ 直接系统讲解，不再引导。
- 之后三个建模判断题（emoji 标签 embed / 评论 reference / 订单价格快照 embed）**全对**。
- 三个选型题（操作日志→Mongo、提现流水→PG、团队权限→PG）**全对**。

### 3.2 检查题：filter 写对了，但 `Ture` 拼写错误

- 用户：`find({"tags": "backend", "done": Ture})`
- 现象：`NameError`（`Ture` 未定义）
- 原因：Python 布尔值是 `True`，大小写敏感
- 解决：`{"tags": "backend", "done": False}` —— 多个条件并列 = AND，顺序无关

### 3.3 练习 1：`db.inserted_id({...})` —— 把「结果对象的属性」当成了函数

- 第一次：`return db.inserted_id({title: title, done: done})`
- 现象：`db` 未定义 / `inserted_id` 不存在；key 是变量不是字符串；没 `await`
- 原因：以为 `inserted_id` 是一个函数，把文档传进去就得到 id
- 实际链路：`insert_one(doc)` → `InsertOneResult` → `.inserted_id` → `ObjectId` → `str()`
- 用户第二次改成 `coc = inserted_id({...})`，仍然把 `inserted_id` 当函数
- 解决：Claude 直接给出两行并讲链路：
  ```python
  result = await todos.insert_one({"title": title, "done": done})
  return str(result.inserted_id)
  ```

### 3.4 练习 2：漏 `await`

- 用户：`return todos.find_one({"title": title})`
- 现象：测试拿到协程对象，不是 dict / None
- 原因：motor 所有操作都是 async
- 解决：`return await todos.find_one({"title": title})`

### 3.5 练习 3：函数体是空的

- 现象：`SyntaxError: expected an indented block`
- 原因：删掉了 `# TODO / pass` 但没写实现
- 解决：补全函数体

### 3.6 聚合管道三连错（本次最大薄弱点）

**第 1 次尝试**：

```python
{"$group": {"_id": "$done", "_id": "owner.username", "count": {"$sum": 1}}}
```

- 现象：输出 `[{'_id': 'owner.username', 'count': 5}]`
- 原因 1：Python dict **重复 key 静默覆盖**，前面 `"$done"` 消失
- 原因 2：`"owner.username"` 少了 `$` 前缀 → 当成字符串字面量分组
- 原因 3：完全没有过滤阶段

**第 2 次尝试**：

```python
{"$group": {"_id": "$done", "_id2": "$owner.username", "count": {"$sum": 1}}}
```

- 现象：报错 `The field '_id2' must be an accumulator object`
- 原因：以为 `$group` 里可以列多个分组字段。实际 `$group` 只有 `_id`（分组依据）+ 累加器，其他 key 都会被要求是累加器

**第 3 次尝试**：

```python
{"$group": {"_id": "$done and $owner.username", "count": {"$sum": 1}}}
```

- 现象：输出 `[{'_id': None, 'count': 5}]`
- 原因：把多个条件用 `and` 拼进一个字段路径，Mongo 找不到该字段 → 全归 null 组

**根因**：没有建立「pipeline 是一串阶段，一个 dict 干一件事」的模型，一直想把过滤和分组塞进同一个 `$group`。

**纠正过程**：
1. 跑正确 pipeline，展示数据流：5 条 → `$match` → 3 条 → `$group` → alice/bob/carol 各 1
2. 类比 JS `filter().reduce()`、Excel 透视表（筛选 → 行标签 → 值）
3. 记死三条：`$group` = `_id`（一个分组表达式）+ 累加器；筛选用 `$match` 且放前面；多步骤 = 列表多个 dict
4. 最后一道「只统计 done=True、按 owner.username 分组」用户仍卡 → 直接给答案并逐行讲

**正确答案**：

```python
pipeline = [
    {"$match": {"done": True}},
    {"$group": {"_id": "$owner.username", "count": {"$sum": 1}}},
]
# 输出: [{'_id': 'alice', 'count': 1}, {'_id': 'bob', 'count': 1}]
```

**复合分组**（真要按两个字段分组时）：

```python
{"$group": {"_id": {"done": "$done", "username": "$owner.username"}, "count": {"$sum": 1}}}
```

---

## 四、踩坑速查表

| 错误写法 | 报错 / 现象 | 正确写法 |
|---|---|---|
| `db.inserted_id(doc)` | NameError / `db` 不存在 | `r = await todos.insert_one(doc); str(r.inserted_id)` |
| `{title: title, done: done}` | key 是变量 | `{"title": title, "done": done}` |
| `return todos.find_one(...)` 不 await | 返回协程对象 | `return await todos.find_one(...)` |
| `{"done": Ture}` | NameError | `{"done": True}` |
| `update_one(f, {"done": True})` | 文档被整个替换，其他字段丢失 | `{"$set": {"done": True}}` |
| `{"$group": {..., "_id": "$a", "_id": "$b"}}` | 重复 key 静默覆盖，只剩后者 | 复合 key：`"_id": {"x": "$a", "y": "$b"}` |
| `{"$group": {"_id": ..., "_id2": "$b"}}` | `_id2 must be an accumulator object` | 其他 key 只能是 `$sum` 等累加器 |
| `{"$group": {"_id": "$a and $b"}}` | 全归 `_id: None` 一组 | `$match` 过滤 + `$group` 分组，分两个阶段 |
| 用字符串 id 查 ObjectId 字段 | 永远查不到 | 存/查都用同一个 ObjectId 对象 |

---

## 五、待复习 / 薄弱点

1. **聚合管道**：`$match` + `$group` 的分工与顺序，连错 3 次，需要再练几个 pipeline 巩固。
2. **`$` 前缀语义**：带 `$` = 取字段值，不带 = 字符串字面量。
3. **dict 重复 key 静默覆盖**：第 3 次以上栽在这（JWT item 11、密码 item 13 也踩过）。写 dict 时检查有没有同名 key。
4. **ObjectId 类型一致性**：reference 查询时，字符串和 ObjectId 不能混用。
5. **async 漏 `await`**：motor 所有 I/O 操作都要 await。
