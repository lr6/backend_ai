"""
第六阶段 · 32 System Design — 短链接系统、Twitter 关注信息流与即时聊天

练习 1–12 已完成，复习时可对照同目录的 notes.md。
从项目根目录运行 .venv/bin/python 6生产就绪/32SystemDesign/practice.py
练习 3、4、7、9 使用本机 Redis 的 15 号库，每次只操作本次生成的随机测试 key。
"""

import asyncio
import heapq
import itertools
from uuid import uuid4

import redis


# ===== 练习 1：估算创建与跳转的请求量 =====
def estimate_qps(daily_creates: int, daily_redirects: int) -> tuple[float, float]:
    """
    根据每天创建短链接和访问短链接的次数，估算两种请求的平均每秒请求数。
    返回 (创建 QPS, 跳转 QPS)，保留小数，不取整。输入均为非负整数。
    例如：estimate_qps(86_400, 8_640_000) → (1.0, 100.0)
    """
    daily_seconds = 86400
    return (daily_creates / daily_seconds, daily_redirects / daily_seconds)


# ===== 练习 2：把自增 ID 转换成 6 位短码 =====
CHARS = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode_base62(link_id: int) -> str:
    """
    按 CHARS 的顺序把整数 ID 编码为 Base62 字符串，左侧补 0 至 6 位。
    本题保证 0 <= link_id < 62 ** 6。
    例如：72 → "00001a"，100 → "00001C"。
    """
    y = []
    a, b = divmod(link_id, 62)
    y.append(b)
    while a > 0:
        a, b = divmod(a, 62)
        y.append(b)

    # 余数从低位到高位排列，倒过来查字符表。
    code = ""
    for remainder in reversed(y):
        code += CHARS[remainder]
    return code.zfill(6)


# ===== 练习 3：两个 Pod 竞争同一把 Redis 锁 =====
def acquire_lock(client, key: str, token: str, ttl: int) -> bool:
    """
    用一条 SET 命令抢锁。只有 key 不存在时才写入 token，过期时间为 ttl 秒。
    token 由调用者生成，每次抢锁使用新的 UUID。返回布尔值。
    例如：acquire_lock(client, "lock:sync", "A", 30) → True
    锁还在时 B 再抢 → False，原来的持有者和过期时间都不变。
    """
    return bool(client.set(key, token, nx=True, ex=ttl))


def release_lock(client, key: str, token: str) -> bool:
    """
    用 Lua 原子地检查持有者并删除锁。锁不存在或 token 不匹配时返回 False。
    例如：A 持锁时 release_lock(client, "lock:sync", "B") → False
    换成 A 的 token → True，锁被删除。
    """
    script = """
    if redis.call("GET", KEYS[1]) == ARGV[1] then
        return redis.call("DEL", KEYS[1])
    end
    return 0
    """
    # 1 表示传入一个 Redis 键，后面的 token 是脚本参数。
    return bool(client.eval(script, 1, key, token))


def renew_lock(client, key: str, token: str, ttl: int) -> bool:
    """
    用 Lua 原子地检查持有者并重设剩余秒数。锁不存在或 token 不匹配时返回 False。
    例如：A 持锁时 renew_lock(client, "lock:sync", "A", 60) → True
    剩余时间变为 60 秒，锁的持有者仍是 A。
    """
    script = """
        if redis.call("GET", KEYS[1]) ~= ARGV[1] or  not redis.call("GET", KEYS[1]) then
            return 0
        end
        redis.call("EXPIRE", KEYS[1], ARGV[2])
        return 1
    """
    return bool(client.eval(script, 1, key, token, ttl))


# ===== 练习 4：把一条推文投递到一个粉丝的收件箱 =====
def deliver_tweet(client, key: str, tweet_id: str, published_at: int) -> None:
    """
    将推文 ID 写入指定的 Redis ZSet，用原始发布时间戳排序。无需返回值。
    同一条消息重试时参数不变。不同推文即使同时发布，也要各保留一条。
    例如：向空收件箱依次投递 ("A", 100)、("B", 200)、("A", 100)，
    按发布时间从新到旧读取，应得到 ["B", "A"]。
    """
    client.zadd(key, {tweet_id: published_at})


# ===== 练习 5：用 heapq 合并收件箱和大 V 时间线 =====
def merge_feed(sources: list[list[tuple[str, int]]], limit: int) -> list[str]:
    """
    每个来源按发布时间从新到旧排列，元素为 (tweet_id, published_at)。
    用 heapq 做 K 路归并，返回最新的最多 limit 条推文 ID。limit >= 0。
    本题保证 ID 不重复。时间相同时，来源下标小的优先，同一来源保留原顺序。
    不修改原列表。来源可以为空。
    例如：merge_feed([[("A", 100), ("B", 95)], [("C", 100)]], 2) → ["A", "C"]
    """
    # 先把每个非空来源的第一条放入堆。
    heap = []
    for index, source in enumerate(sources):
        if not source:
            continue
        tweet_id, published_at = source[0]
        heapq.heappush(heap, (-published_at, index, 0))
    # 每次取出一条，记录 ID，再从对应来源补充下一条，直到取够或堆空。
    result = []
    while heap and len(result) < limit:
        _, source_idx, tweet_idx = heapq.heappop(heap)
        tweet_id, published_at = sources[source_idx][tweet_idx]
        result.append(tweet_id)

        if tweet_idx + 1 < len(sources[source_idx]):
            tweet_id, published_at = sources[source_idx][tweet_idx+1]
            heapq.heappush(heap, (-published_at, source_idx, tweet_idx+1))


    return result


# ===== 练习 6：组装一页信息流 =====
def build_feed_page(
    candidates: list[tuple[int, int]],
    rows: list[tuple[int, str]],
    page_size: int,
) -> tuple[list[tuple[int, str]], tuple[int, int] | None, bool]:
    """
    candidates 是游标之后按 (published_at, tweet_id) 降序排好的候选，
    最多有 page_size + 1 条。page_size 至少为 1。
    rows 模拟数据库批量返回的 (tweet_id, 正文)，顺序不定，已删除的推文缺席。
    返回 (本页推文列表, next_cursor, has_more)。
    本页按候选顺序返回，跳过删帖，不用额外那条补位。
    有更多候选时，游标取本页最后一个候选的 (published_at, tweet_id)，
    即使它已被删除。没有更多候选时，游标为 None。
    例如：build_feed_page([(100, 5), (100, 4), (99, 8)], [(5, "A")], 2)
    → ([(5, "A")], (100, 4), True)
    """
    # 先确定游标，即使页尾的推文已删除，也能从下一条候选继续。
    has_more = len(candidates) > page_size
    page = candidates[:page_size]
    next_cursor = page[-1] if has_more else None

    # 数据库返回顺序不固定，按本页候选顺序取正文。
    tweet_map = dict(rows)
    result = []
    for _, tweet_id in page:
        if tweet_id in tweet_map:
            result.append((tweet_id, tweet_map[tweet_id]))

    return result, next_cursor, has_more


# ===== 练习 7A：一次 Pipeline 读取一批来源 =====
def fetch_feed_batch(
    client, keys: list[str], upper_bound: str, limit: int
) -> list[list[str]]:
    """
    keys 至少包含一个来源键。每个 ZSet 的 score 都是 0，member 是
    六位发布时间和六位推文 ID 拼成的字符串，如 "000500:000099"。
    用非事务 Pipeline，每个来源按字典序倒序取最多 limit 条，整批执行一次。
    upper_bound 已经是 Redis 的字典序上界，首页为 "+"，翻页时如 "(000500:000100"。
    按 keys 的顺序返回各路结果，空来源保留空列表。客户端已解码为字符串。
    例如：收件箱有 100、99 两条同秒推文，作者 A 没有推文。
    fetch_feed_batch(client, ["inbox", "A"], "(000500:000100", 2)
    → [["000500:000099"], []]
    """
    # 创建非事务 Pipeline，把每个来源的 ZREVRANGEBYLEX 查询加入队列。
    pipe = client.pipeline(transaction=False)
    for key in keys:
        pipe.zrevrangebylex(
            key,
            max=upper_bound,
            min="-",
            start=0,
            num=limit
        )
    return pipe.execute()


# ===== 练习 7B：分批读取并保留全局 Top K =====
def fetch_feed_candidates(
    client,
    keys: list[str],
    cursor: tuple[int, int] | None,
    page_size: int,
    batch_size: int,
) -> list[tuple[int, int]]:
    """
    按 keys 的顺序分批调用练习 7A，每批 batch_size 个来源，最后一批可以更少。
    page_size 和 batch_size 均为正数。所有来源的推文 ID 互不重复。
    首页 cursor 为 None。后续各批共用同一个 (published_at, tweet_id) 排他游标。
    每路最多取 K = page_size + 1 条。每批做一次 K 路归并，只保留全局前 K 条，
    不累积所有批次。按时间、ID 双降序返回整数元组，供练习 6 使用。
    例如：A 有 "000500:000099"，B 有 "000500:000100"。
    fetch_feed_candidates(client, ["A", "B"], None, 1, 1)
    → [(500, 100), (500, 99)]
    """
    # 确定 K，把游标转换为 7A 需要的上界。两个数字都要在左侧补零至六位。
    # 分批读取，每批都将上批保留的 Top K 作为一个额外的有序来源。
    # 按定宽字符串倒序归并，可用 heapq.merge 和 itertools.islice 截取前 K 条。
    # 将最后保留的字符串解析成整数元组。没有来源时返回空列表。
    k = page_size + 1
    if cursor is None:
        upper_bound = "+"
    else:
        published_at, tweet_id = cursor
        upper_bound = f"({published_at:06d}:{tweet_id:06d}"

    top_k = []
    for i in range(0, len(keys), batch_size):
        batch_keys = keys[i: i + batch_size]
        batch_results = fetch_feed_batch(client, batch_keys, upper_bound, k)
        merged = heapq.merge(top_k, *batch_results, reverse=True)
        top_k = list(itertools.islice(merged, k))

    result = []
    for member in top_k:
        published_at, tweet_id = member.split(":")
        result.append((int(published_at), int(tweet_id)))
    return result


# ===== 练习 8：计算聊天消息的累计 ACK =====
def advance_ack(cursor: int, received: set[int]) -> int:
    """
    返回这台设备在当前会话中已连续保存到的最大序号。
    消息从 1 开始连续编号。cursor 是上次确认的位置，初始为 0。
    received 包含本地已保存的消息序号，包括刚保存的消息，可能含旧序号。
    例如：advance_ack(81, {82, 83, 84, 86}) → 84，因为还缺 85。
    """
    while cursor + 1 in received:
        cursor += 1
    return cursor


# ===== 练习 9：只给当前 WebSocket 连接续期 =====
def renew_connection(
    client, key: str, device: str, expected_route: str, ttl: int
) -> bool:
    """
    用 Lua 原子地校验连接并更新该设备的字段 TTL（单位为秒，ttl > 0）。
    Hash 的字段是设备名，值是包含 Pod 和连接 ID 的完整路由。
    仅在路由完全匹配时续期并返回 True。字段缺失或路由不匹配时返回 False。
    不创建或覆盖路由，不改变其他设备和整个 Key 的 TTL。
    例如：若 user:B 的 iphone 当前为 pod:2:bbb，
    renew_connection(client, "user:B", "iphone", "pod:2:aaa", 30) → False
    renew_connection(client, "user:B", "iphone", "pod:2:bbb", 30) → True
    """
    script = """
    if redis.call("HGET", KEYS[1], ARGV[1]) == ARGV[2] then
        redis.call("HEXPIRE", KEYS[1], ARGV[3], "FIELDS", 1, ARGV[1])
        return 1
    end
    return 0
    """
    return bool(client.eval(script, 1, key, device, expected_route, ttl))


# ===== 练习 10：同一 Pod 向多个设备并发发送消息 =====
async def send_to_devices(devices: dict, content: str) -> list[str]:
    """
    devices 是一个用户在本 Pod 上的 {设备名: WebSocket}，例如 connections["B"]。
    并发调用每台设备的 ws.send_text(content) 各一次，等所有发送结束。
    正常返回 None 或 True 都算成功。某台设备抛出 Exception 时，其他设备仍要发送。
    按发送开始时的顺序返回失败设备名，即使等待期间设备从字典中被移除。
    没有失败或没有设备时返回 []。
    例如：手机断网，电脑正常，await send_to_devices(
        {"iphone": ws_1, "macbook": ws_2}, "你好"
    ) → ["iphone"]
    """
    snapshot_devices = devices.copy()
    tasks = [
        asyncio.wait_for(ws.send_text(content), timeout = 3)
        for ws in snapshot_devices.values()
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    failed_devices = []
    for device, result in zip(snapshot_devices, results):
        if isinstance(result, Exception):
            failed_devices.append(device)
    return failed_devices


# ===== 练习 11A：把批量补收的消息按用户和设备分组 =====
def group_messages(rows: list[dict]) -> dict[tuple[str, str], list[dict]]:
    """
    每行包含 receiver_id、device_id、conversation_id、seq 和 content。
    返回以 (receiver_id, device_id) 为键的字典，每组保留完整消息行及输入顺序。
    SQL 已保证同会话内的消息有序。不同会话的 seq 不能直接比较，无需重新排序。
    例如：若 a 和 b 都发给 A 的 iphone，则 [a, b] → {("A", "iphone"): [a, b]}。
    """
    groups = {}
    for row in rows:
        key = (row["receiver_id"], row["device_id"])
        if key not in groups:
            groups[key] = []

        groups[key].append(row)
    return groups


# ===== 练习 11B：单台设备按序补收 =====
async def send_in_order(ws, rows: list[dict]) -> bool:
    """
    rows 是练习 11A 分给一台设备的消息列表。按输入顺序用 ws.send_json(row)
    发送完整字典，等上一条发送完成后再发下一条。
    全部发送完成或列表为空时返回 True。遇到 ConnectionError 立即停止并返回 False。
    例如：发送 81、82、83、84 时，若 82 断开，只尝试 81、82，返回 False。
    返回值仅表示发送操作是否完成，不代表客户端已 ACK。
    """
    for row in rows:
        try:
            await ws.send_json(row)
        except ConnectionError:
            return False
    return True


# ===== 练习 11C：多台设备并发补收 =====
async def deliver_pending(connections: dict, rows: list[dict]) -> dict[tuple[str, str], bool]:
    """
    connections 的结构是 {用户 ID: {设备 ID: WebSocket}}。rows 与 11A 输入相同。
    复用 group_messages 分组。跳过找不到用户或设备的组。
    不同设备并发发送，每台设备调用一次 send_in_order，等所有设备完成。
    返回各组的发送结果。没有可发送的组时返回 {}。
    例如：A 的手机中途断开，电脑发完，B 离线
    → {("A", "iphone"): False, ("A", "macbook"): True}。
    """
    groups = group_messages(rows)
    tasks = {}  # 新建一个空字典
    for (user_id, device_id), messages in groups.items():
        ws = connections.get(user_id, {}).get(device_id)
        if ws is None:
            continue
        tasks[(user_id, device_id)] = send_in_order(ws, messages)
    results = await asyncio.gather(*tasks.values())
    return dict(zip(tasks.keys(), results))


# ===== 练习 12：判断何时发送累计 ACK =====
def ack_to_send(last_ack: int, received: set[int], elapsed_ms: int, need_resend_ack: bool = False) -> int | None:
    """
    last_ack 是上次发送的 ACK 序号，received 是这台设备在当前会话已保存的序号集合。
    elapsed_ms 是本批第一条待确认消息已等待的毫秒数，由调用方传入，无需 sleep。
    复用练习 8 的 advance_ack 找到连续保存到的位置。
    自上次 ACK 起新增的连续消息达到 50 条，或等待达到 1000 毫秒时，返回最新连续序号。
    收到已确认过的重复消息时，调用方传入 need_resend_ack=True。
    此时即使游标没有推进，等满 1000 毫秒也要重发上次的 ACK。无需发送时返回 None。
    例如：ack_to_send(85, {86, 87, 88, 89, 90, 91, 92}, 1000) → 92
    """
    cursor = advance_ack(last_ack, received)
    count = cursor - last_ack
    if count == 0 and not need_resend_ack:
        return None
    if count >= 50 or elapsed_ms >= 1000:
        return cursor
    return None




# ============================================
# 测试代码，不要修改下面内容
# ============================================
if __name__ == "__main__":
    errors = []
    cases = [
        ((86_400, 8_640_000), (1.0, 100.0)),
        ((43_200, 172_800), (0.5, 2.0)),
        ((0, 864_000), (0.0, 10.0)),
        ((172_800, 0), (2.0, 0.0)),
    ]
    for args, expected in cases:
        try:
            actual = estimate_qps(*args)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ estimate_qps{args}")
        else:
            errors.append(f"❌ estimate_qps{args} 期望 {expected}，实际 {actual}")
    code_cases = [
        (0, "000000"),
        (10, "00000a"),
        (61, "00000Z"),
        (62, "000010"),
        (72, "00001a"),
        (100, "00001C"),
        (3844, "000100"),
        (4525, "0001aZ"),
        (62 ** 6 - 1, "ZZZZZZ"),
    ]
    for link_id, expected in code_cases:
        try:
            actual = encode_base62(link_id)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ encode_base62({link_id})")
        else:
            errors.append(
                f"❌ encode_base62({link_id}) 期望 {expected!r}，实际 {actual!r}"
            )

    # 两个独立客户端模拟两个 Pod。每项单独准备数据，可以逐个实现函数。
    pod_a = redis.Redis(host="127.0.0.1", port=6379, db=15, decode_responses=True)
    pod_b = redis.Redis(host="127.0.0.1", port=6379, db=15, decode_responses=True)
    key = f"practice:32:lock:{uuid4().hex}"
    a, b = uuid4().hex, uuid4().hex
    owners = {a: "A", b: "B", None: None}
    # 每行依次给出场景、初始持有者、操作、参数、期望返回值、最终持有者和 TTL。
    lock_cases = [
        ("A 抢空锁", None, acquire_lock, (pod_a, key, a, 30), True, a, 30),
        ("A 持锁时 B 抢锁", a, acquire_lock, (pod_b, key, b, 60), False, a, 30),
        ("A 释放自己的锁", a, release_lock, (pod_a, key, a), True, None, -2),
        ("B 接手后 A 释放旧锁", b, release_lock, (pod_a, key, a), False, b, 30),
        ("释放不存在的锁", None, release_lock, (pod_a, key, a), False, None, -2),
        ("A 给自己续期", a, renew_lock, (pod_a, key, a, 60), True, a, 60),
        ("B 接手后 A 尝试续期", b, renew_lock, (pod_a, key, a, 60), False, b, 30),
        ("给不存在的锁续期", None, renew_lock, (pod_a, key, a, 60), False, None, -2),
    ]
    try:
        pod_a.ping()
        for name, owner, action, args, result, final_owner, ttl in lock_cases:
            pod_a.delete(key)
            if owner is not None:
                pod_a.set(key, owner, ex=30)
            try:
                actual = action(*args)
            except Exception as exc:
                actual = f"{type(exc).__name__}: {exc}"
            current = pod_b.get(key)
            seconds = pod_b.ttl(key)
            ttl_ok = seconds == ttl or (ttl > 0 and seconds == ttl - 1)
            if actual is result and current == final_owner and ttl_ok:
                print(f"✅ {name}")
            else:
                errors.append(
                    f"❌ {name}（返回值、持有者、TTL）"
                    f"期望 {(result, owners[final_owner], ttl)}，"
                    f"实际 {(actual, owners.get(current, current), seconds)}"
                )
    except redis.RedisError as exc:
        errors.append(f"❌ 期望本机 Redis 可用，实际 {exc}")
    finally:
        try:
            pod_a.delete(key)
        except redis.RedisError as exc:
            errors.append(f"❌ 期望清理测试 key，实际 {exc}")
        pod_a.close()
        pod_b.close()

    feed_key = f"practice:32:feed:{uuid4().hex}"
    feed_cases = [
        ("首次投递", [("A", 100)], [("A", 100)]),
        ("旧推文晚到", [("B", 200), ("A", 100)], [("B", 200), ("A", 100)]),
        ("旧消息重试", [("A", 100), ("B", 200), ("A", 100)], [("B", 200), ("A", 100)]),
        ("同时发布两条", [("A", 100), ("B", 100)], [("B", 100), ("A", 100)]),
    ]
    with redis.Redis(host="127.0.0.1", port=6379, db=15, decode_responses=True) as client:
        try:
            for name, deliveries, expected in feed_cases:
                client.delete(feed_key)
                try:
                    for tweet_id, published_at in deliveries:
                        deliver_tweet(client, feed_key, tweet_id, published_at)
                    actual = client.zrevrange(feed_key, 0, -1, withscores=True)
                except Exception as exc:
                    actual = f"{type(exc).__name__}: {exc}"
                if actual == expected:
                    print(f"✅ {name}")
                else:
                    errors.append(f"❌ {name} 期望 {expected!r}，实际 {actual!r}")
        except redis.RedisError as exc:
            errors.append(f"❌ 期望本机 Redis 可用，实际 {exc}")
        finally:
            try:
                client.delete(feed_key)
            except redis.RedisError as exc:
                errors.append(f"❌ 期望清理收件箱，实际 {exc}")

    inbox = [("A", 100), ("B", 95), ("C", 80), ("D", 70)]
    timeline_1 = [("E", 98), ("F", 90), ("G", 60)]
    timeline_2 = [("H", 99), ("I", 85), ("J", 75)]
    merge_cases = [
        ("三路取最新五条", [inbox, timeline_1, timeline_2], 5, ["A", "H", "E", "B", "F"]),
        ("同时发布都保留", [[("Z", 100), ("Y", 100)], [("A", 100)]], 3, ["Z", "Y", "A"]),
        ("一路耗尽后继续", [[("K", 101)], inbox], 3, ["K", "A", "B"]),
        ("跳过空来源且总数不足", [[], timeline_1, []], 5, ["E", "F", "G"]),
        ("所有来源都为空", [[], []], 3, []),
        ("没有来源", [], 3, []),
        ("请求零条", [inbox], 0, []),
    ]
    for name, sources, limit, expected in merge_cases:
        inputs = [source.copy() for source in sources]
        try:
            actual = merge_feed(inputs, limit)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual != expected:
            errors.append(f"❌ {name} 期望 {expected!r}，实际 {actual!r}")
        elif inputs != sources:
            errors.append(f"❌ {name} 期望输入保持 {sources!r}，实际 {inputs!r}")
        else:
            print(f"✅ {name}")

    candidates = [(102, 105), (100, 103), (100, 101), (99, 110)]
    page_cases = [
        ("时间相同也要分两页", candidates[:3], [(103, "B"), (105, "A")], 2,
         ([(105, "A"), (103, "B")], (100, 103), True)),
        ("下一页从上次多取的候选开始", candidates[2:], [(110, "D"), (101, "C")], 2,
         ([(101, "C"), (110, "D")], None, False)),
        ("页尾被删仍推进游标", candidates[:3], [(105, "A")], 2,
         ([(105, "A")], (100, 103), True)),
        ("整页被删仍有下一页", candidates[:3], [], 2,
         ([], (100, 103), True)),
        ("多取的候选不进入本页", candidates[:2], [(105, "A"), (103, "B")], 1,
         ([(105, "A")], (102, 105), True)),
        ("末页不足一页", candidates[3:], [(110, "D")], 2,
         ([(110, "D")], None, False)),
        ("没有候选", [], [], 2, ([], None, False)),
    ]
    for name, batch, rows, page_size, expected in page_cases:
        try:
            actual = build_feed_page(batch, rows, page_size)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name} 期望 {expected!r}，实际 {actual!r}")

    # 练习 7 使用独立的 ZSet，第二个来源故意留空。
    from unittest.mock import patch

    prefix = f"practice:32:batch:{uuid4().hex}"
    keys = [f"{prefix}:{i}" for i in range(5)]
    members = [
        ["000500:000099", "000400:000120", "000300:000001", "000100:000002"],
        [],
        ["000500:000100", "000490:000096"],
        ["000600:000103", "000480:000111"],
        ["000500:000105", "000200:000010"],
    ]
    # 记录每次 execute 的查询数量，仍由真实 Redis 执行命令。
    batch_sizes = []
    redis_execute = redis.client.Pipeline.execute

    def record_batch(pipe, *args, **kwargs):
        """记录一批的大小并转发请求。例如：两条查询 → 记录 2，返回原始结果。"""
        batch_sizes.append(len(pipe))
        if pipe.transaction:
            raise AssertionError("本题只读，请使用非事务 Pipeline")
        return redis_execute(pipe, *args, **kwargs)

    # 每个场景给出函数、参数、预期结果和每次 Pipeline 提交的查询数。
    batch_cases = [
        ("7A 首页保留空来源", fetch_feed_batch, (keys[:3], "+", 2),
         [members[0][:2], [], members[2]], [3]),
        ("7A 排除游标，保留同秒更小的 ID", fetch_feed_batch,
         ([keys[2], keys[0]], "(000500:000100", 1),
         [["000490:000096"], ["000500:000099"]], [2]),
        ("7B 末批新推文进入前三", fetch_feed_candidates, (keys, None, 2, 2),
         [(600, 103), (500, 105), (500, 100)], [2, 2, 1]),
        ("7B 每批都用同一游标", fetch_feed_candidates, (keys, (500, 105), 2, 2),
         [(500, 100), (500, 99), (490, 96)], [2, 2, 1]),
        ("7B 分批大小不影响结果", fetch_feed_candidates, (keys, (500, 105), 2, 5),
         [(500, 100), (500, 99), (490, 96)], [5]),
        ("7B 一路独占前 K 条", fetch_feed_candidates, (keys[:2], None, 2, 1),
         [(500, 99), (400, 120), (300, 1)], [1, 1]),
        ("7B 游标之后不足一页", fetch_feed_candidates, (keys, (300, 1), 3, 3),
         [(200, 10), (100, 2)], [3, 2]),
        ("7B 没有来源", fetch_feed_candidates, ([], None, 2, 2), [], []),
    ]
    with redis.Redis(host="127.0.0.1", port=6379, db=15, decode_responses=True) as client:
        try:
            for key, source in zip(keys, members):
                if source:
                    client.zadd(key, dict.fromkeys(source, 0))
            for name, action, args, expected, sizes in batch_cases:
                batch_sizes.clear()
                try:
                    with patch.object(redis.client.Pipeline, "execute", record_batch):
                        actual = action(client, *args)
                except Exception as exc:
                    actual = f"{type(exc).__name__}: {exc}"
                if actual != expected:
                    errors.append(f"❌ {name} 期望 {expected!r}，实际 {actual!r}")
                elif batch_sizes != sizes:
                    errors.append(f"❌ {name} 每批查询数期望 {sizes}，实际 {batch_sizes}")
                else:
                    print(f"✅ {name}")
        except redis.RedisError as exc:
            errors.append(f"❌ 期望准备练习 7 的来源，实际 {exc}")
        finally:
            try:
                client.delete(*keys)
            except redis.RedisError as exc:
                errors.append(f"❌ 期望清理练习 7 的测试 key，实际 {exc}")

    ack_cases = [
        ("8 补齐 82，仍缺 85", 81, {82, 83, 84, 86}, 84),
        ("8 先收到 83，仍缺 82", 81, {83, 84, 86}, 81),
        ("8 没有新消息", 81, set(), 81),
        ("8 只有重复投递的旧消息", 81, {79, 80, 81}, 81),
        ("8 首次同步", 0, {1, 2, 3}, 3),
        ("8 补齐最后一个缺口", 84, {83, 84, 85, 86}, 86),
    ]
    for name, cursor, received, expected in ack_cases:
        try:
            actual = advance_ack(cursor, received)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name} 期望 {expected}，实际 {actual!r}")

    # 每个用例从相同的两条在线记录开始。用剩余秒数检查续期，不必等待过期。
    routes = {"iphone": "pod:2:bbb", "macbook": "pod:5:ccc"}
    heartbeat_cases = [
        ("9 手机心跳只续手机", "iphone", "pod:2:bbb", True),
        ("9 电脑心跳只续电脑", "macbook", "pod:5:ccc", True),
        ("9 同 Pod 重连后旧心跳迟到", "iphone", "pod:2:aaa", False),
        ("9 跨 Pod 重连后旧心跳迟到", "iphone", "pod:1:aaa", False),
        ("9 离线设备不能靠心跳重新注册", "tablet", "pod:4:ddd", False),
    ]
    with redis.Redis(host="127.0.0.1", port=6379, db=15, decode_responses=True) as client:
        for name, device, route, expected in heartbeat_cases:
            key = f"practice:chat:{uuid4().hex}"
            try:
                client.hset(key, mapping=routes)
                client.hexpire(key, 120, *routes)
                actual = renew_connection(client, key, device, route, 300)
                current = client.hgetall(key)
                remaining = dict(zip(routes, client.httl(key, *routes)))
                if actual is not expected:
                    errors.append(f"❌ {name} 期望 {expected}，实际 {actual!r}")
                elif current != routes:
                    errors.append(f"❌ {name} 期望 {routes}，实际 {current}")
                elif (key_ttl := client.ttl(key)) != -1:
                    errors.append(f"❌ {name} 期望 Key TTL 为 -1，实际 {key_ttl}")
                else:
                    for field, seconds in remaining.items():
                        target = 300 if expected and field == device else 120
                        if not target - 5 <= seconds <= target:
                            errors.append(
                                f"❌ {name} 期望 {field} 约 {target} 秒，实际 {seconds} 秒"
                            )
                            break
                    else:
                        print(f"✅ {name}")
            except Exception as exc:
                errors.append(f"❌ {name} 期望 {expected}，实际 {type(exc).__name__}: {exc}")
            finally:
                try:
                    client.delete(key)
                except redis.RedisError as exc:
                    errors.append(f"❌ 期望清理练习 9 的测试 key，实际 {exc}")

    # 练习 10 使用模拟连接。并发用例中，手机等电脑开始发送后才能完成。
    from types import SimpleNamespace
    from unittest.mock import AsyncMock

    async def check_delivery(outcomes, scenario):
        """模拟一次多端投递。例如：电脑成功、手机失败 → 检查发送次数并返回失败名单。"""
        sockets = {}
        for device, outcome in outcomes.items():
            send = AsyncMock()
            if isinstance(outcome, Exception):
                send.side_effect = outcome
            else:
                send.return_value = outcome
            sockets[device] = SimpleNamespace(send_text=send)

        if scenario == "slow":
            started = asyncio.Event()

            async def slow_phone(content):
                """模拟慢手机。例如：收到“你好”后等电脑开始发送，再抛出连接异常。"""
                await started.wait()
                raise ConnectionError("手机断开")

            sockets["iphone"].send_text.side_effect = slow_phone
            sockets["macbook"].send_text.side_effect = lambda content: started.set()
        elif scenario == "disconnect":
            async def disconnect_phone(content):
                """模拟手机在发送中掉线。例如：发送“你好”时移除 iphone 并抛出连接异常。"""
                sockets.pop("iphone")
                raise ConnectionError("手机断开")

            sockets["iphone"].send_text.side_effect = disconnect_phone

        original = sockets.copy()
        failed = await asyncio.wait_for(send_to_devices(sockets, "你好"), timeout=2)
        if failed is not None:
            for socket in original.values():
                socket.send_text.assert_awaited_once_with("你好")
        return failed

    delivery_cases = [
        ("10 没有在线设备", {}, None, []),
        ("10 正常返回 None 或 True", {"iphone": None, "macbook": True}, None, []),
        ("10 单台断开", {"iphone": ConnectionError("断开"), "ipad": None}, None, ["iphone"]),
        ("10 多台失败按原顺序返回",
         {"macbook": RuntimeError("关闭"), "ipad": True, "iphone": ConnectionError("断开")},
         None, ["macbook", "iphone"]),
        ("10 慢手机不阻塞电脑", {"iphone": None, "macbook": None}, "slow", ["iphone"]),
        ("10 发送中移除手机，失败设备仍是手机",
         {"iphone": None, "macbook": None}, "disconnect", ["iphone"]),
    ]
    for name, outcomes, scenario, expected in delivery_cases:
        try:
            actual = asyncio.run(check_delivery(outcomes, scenario))
        except TimeoutError:
            actual = "超时，请检查是否逐台等待发送"
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name} 期望 {expected!r}，实际 {actual!r}")

    phone = {
        "receiver_id": "A", "device_id": "iphone",
        "conversation_id": 1001, "seq": 81, "content": "你好",
    }
    next_message = {**phone, "seq": 82, "content": "在吗"}
    laptop = {**phone, "device_id": "macbook"}
    other_user = {**phone, "receiver_id": "B", "content": "明天见"}
    other_chat = {**phone, "conversation_id": 1002, "seq": 1, "content": "早"}
    group_cases = [
        ("11A 没有待补收消息", [], {}),
        ("11A 同一用户的两台设备", [phone, laptop],
         {("A", "iphone"): [phone], ("A", "macbook"): [laptop]}),
        ("11A 不同用户使用同名设备", [phone, other_user],
         {("A", "iphone"): [phone], ("B", "iphone"): [other_user]}),
        ("11A 交错到达的消息保留组内顺序", [phone, laptop, next_message],
         {("A", "iphone"): [phone, next_message], ("A", "macbook"): [laptop]}),
        ("11A 同一设备跨会话保留输入顺序", [phone, other_chat, next_message],
         {("A", "iphone"): [phone, other_chat, next_message]}),
    ]
    for name, rows, expected in group_cases:
        try:
            actual = group_messages([row.copy() for row in rows])
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name} 期望 {expected!r}，实际 {actual!r}")

    # 练习 11B 记录尝试过的序号，并检查同一条连接上是否同时发送了多条消息。
    batch = [phone, next_message, {**phone, "seq": 83}, {**phone, "seq": 84}]
    ordered_cases = [
        ("11B 空列表", [], None, True, []),
        ("11B 逐条发送", batch, None, True, [81, 82, 83, 84]),
        ("11B 首条断开", batch, 81, False, [81]),
        ("11B 第二条断开", batch, 82, False, [81, 82]),
        ("11B 跨会话保持原顺序", [phone, other_chat, next_message], None, True, [81, 1, 82]),
    ]
    for name, rows, fail_at, expected, expected_seqs in ordered_cases:
        attempts = []
        active = set()
        overlaps = []

        async def record_send(row):
            """模拟发送一行消息。例如：在 82 断开时记录 82 并抛出 ConnectionError。"""
            if active:
                overlaps.append(row["seq"])
            attempts.append(row.copy())
            active.add(row["seq"])
            try:
                await asyncio.sleep(0)
                if row["seq"] == fail_at:
                    raise ConnectionError("设备断开")
            finally:
                active.discard(row["seq"])

        try:
            ws = SimpleNamespace(send_json=record_send)
            actual = asyncio.run(send_in_order(ws, [row.copy() for row in rows]))
            seqs = [row["seq"] for row in attempts]
            if overlaps:
                errors.append(f"❌ {name} 期望串行发送，实际并发发送了 {overlaps}")
            elif actual is not expected or seqs != expected_seqs:
                errors.append(f"❌ {name} 期望 {expected}、{expected_seqs}，实际 {actual!r}、{seqs}")
            elif attempts != rows[:len(expected_seqs)]:
                errors.append(f"❌ {name} 期望 {rows[:len(expected_seqs)]!r}，实际 {attempts!r}")
            else:
                print(f"✅ {name}")
        except Exception as exc:
            errors.append(f"❌ {name} 期望 {expected}、{expected_seqs}，实际 {type(exc).__name__}: {exc}")

    # 练习 11C 用模拟连接记录每台设备实际收到的发送调用。
    async def check_pending(rows, online, scenario):
        """返回投递结果和尝试序号。例如：手机首条断开 → 结果为 False，只尝试 81。"""
        calls = {key: [] for key in online}
        sockets = {}
        computer_started = asyncio.Event()

        for key in online:
            async def send_json(row, target=key):
                """模拟指定设备。例如：手机等待电脑先开始，便可检验两组是否并发。"""
                if target != (row["receiver_id"], row["device_id"]):
                    raise AssertionError(f"发错设备：{target} 收到了 {row!r}")
                calls[target].append(row["seq"])
                if scenario == "parallel":
                    if target == ("A", "iphone"):
                        await computer_started.wait()
                    if target == ("A", "macbook"):
                        computer_started.set()
                if scenario == "disconnect" and target == ("A", "iphone") and row["seq"] == 82:
                    raise ConnectionError("手机断开")

            sockets.setdefault(key[0], {})[key[1]] = SimpleNamespace(send_json=send_json)

        result = await asyncio.wait_for(deliver_pending(sockets, rows), timeout=2)
        return result, calls

    mobile_a, laptop_a, mobile_b = ("A", "iphone"), ("A", "macbook"), ("B", "iphone")
    pending_cases = [
        ("11C 空批次", [], [mobile_a], None, {}, {mobile_a: []}),
        ("11C 跳过离线用户和离线设备", [other_user, laptop, phone], [mobile_a], None,
         {mobile_a: True}, {mobile_a: [81]}),
        ("11C 同名设备分属不同用户", [phone, other_user, next_message], [mobile_a, mobile_b],
         None, {mobile_a: True, mobile_b: True}, {mobile_a: [81, 82], mobile_b: [81]}),
        ("11C 手机等待时电脑仍能发送", [phone, laptop, next_message], [mobile_a, laptop_a],
         "parallel", {mobile_a: True, laptop_a: True}, {mobile_a: [81, 82], laptop_a: [81]}),
        ("11C 手机断开不影响电脑", [*batch, laptop, {**laptop, "seq": 82}], [mobile_a, laptop_a],
         "disconnect", {mobile_a: False, laptop_a: True}, {mobile_a: [81, 82], laptop_a: [81, 82]}),
    ]
    for name, rows, online, scenario, expected, expected_calls in pending_cases:
        try:
            actual, calls = asyncio.run(check_pending([row.copy() for row in rows], online, scenario))
            if actual != expected:
                errors.append(f"❌ {name} 期望 {expected!r}，实际 {actual!r}")
            elif calls != expected_calls:
                errors.append(f"❌ {name} 期望发送 {expected_calls!r}，实际 {calls!r}")
            else:
                print(f"✅ {name}")
        except TimeoutError:
            errors.append(f"❌ {name} 期望 {expected!r}，实际超时，请检查是否逐台等待")
        except Exception as exc:
            errors.append(f"❌ {name} 期望 {expected!r}，实际 {type(exc).__name__}: {exc}")

    ack_timing_cases = [
        ("12 连续 49 条且未到时间", (80, set(range(81, 130)), 999), None),
        ("12 刚好连续 50 条", (80, set(range(81, 131)), 200), 130),
        ("12 只有 12 条但已等 1 秒", (80, set(range(81, 93)), 1000), 92),
        ("12 缺 86，超时只确认到 85", (80, set(range(81, 93)) - {86}, 1200), 85),
        ("12 缺 86，后续消息不能凑满 50 条", (80, set(range(81, 140)) - {86}, 500), None),
        ("12 补齐 86 后确认到 92", (85, set(range(86, 93)), 1000), 92),
        ("12 没有新进度", (85, {84, 85, 87, 88}, 1500), None),
        ("12 重发计时尚差 1 毫秒", (100, {98, 99, 100}, 999, True), None),
        ("12 收到重复消息，满 1 秒重发", (100, {98, 99, 100}, 1000, True), 100),
        ("12 重复消息和新消息合并确认", (100, {98, 99, 100, 101, 102}, 1000, True), 102),
        ("12 重发时不能跳过缺失的 101", (100, {98, 100, 102}, 1000, True), 100),
        ("12 重发标记清除后不重复发送", (100, {98, 99, 100}, 1000, False), None),
    ]
    for name, args, expected in ack_timing_cases:
        try:
            actual = ack_to_send(*args)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name} 期望 {expected!r}，实际 {actual!r}")

    if errors:
        print(f"有 {len(errors)} 个测试没通过：")
        for error in errors:
            print("  " + error)
    else:
        print("🎉 全部通过！32 System Design 练习 1–12 ✅")
