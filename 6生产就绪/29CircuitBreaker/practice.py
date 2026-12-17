"""
第六阶段 · 29 Circuit Breaker（熔断器）— 检验练习

从项目根目录运行
.venv/bin/python 6生产就绪/29CircuitBreaker/practice.py
"""

from collections.abc import Callable

from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential, wait_random_exponential


# ===== 练习 1：一次请求实际调用了几次用户服务？ =====
def count_attempts(outcomes: list[bool], max_retries: int) -> int:
    """
    模拟一次 Todo 请求，返回它实际调用用户服务的总次数。
    outcomes 按顺序给出模拟结果，True 表示成功，False 表示超时。
    首次调用不占重试次数。成功就停止，超时才允许重试。
    max_retries 是最多允许的额外尝试次数，取值非负。
    测试会提供足够的模拟结果，多余的结果不用读取。

    例如 count_attempts([False, True, False], 2) → 2
    第一次超时，第二次成功，第三个结果用不上。
    """
    for i in range(max_retries + 1):
        if outcomes[i]:
            return i + 1
    return max_retries + 1


# ===== 练习 2：用 tenacity 重试读取用户昵称 =====
@retry(
    stop=stop_after_attempt(3),
    retry=retry_if_exception_type(TimeoutError),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    reraise=True
)
def fetch_nickname(request: Callable[[], str]) -> str:
    """
    request 是测试提供的无参函数，每调用一次就模拟一次请求。
    函数体只调用它一次并返回昵称，重试交给装饰器。
    首次失败后最多再试 2 次。只重试 TimeoutError，其他异常直接抛出。
    如果一直超时，向调用方抛出最后一次 TimeoutError。测试会跳过实际等待。

    例如 request 依次超时、超时、返回 "小李" → 返回 "小李"，共调用 3 次。
    """
    return request()


# ===== 练习 3：配置指数退避 =====
def build_backoff(base: float, minimum: float, cap: float) -> wait_exponential:
    """
    返回一个可以传给 @retry 的 wait 参数的 tenacity 等待策略。
    base 是基础秒数，minimum 是单次等待下限，cap 是单次等待上限。
    例如 build_backoff(3, 1, 20) → 前 5 次重试分别等待 3、6、12、20、20 秒。
    测试会模拟请求并记录等待时间，函数里无需循环或 sleep。
    """
    return wait_exponential(
        multiplier=base,
        min=minimum,
        max=cap
    )


# ===== 练习 4：指数退避 + Full Jitter =====
def build_jitter(base: float, cap: float) -> wait_random_exponential:
    """
    返回 Tenacity 的随机指数退避策略。每次从 0 到当次上限之间随机取秒数。
    首次重试的上限从 base 开始，随后翻倍，最多为 cap。
    例如 build_jitter(1, 10) → 前三次范围是 0～1、0～2、0～4 秒，
    实际等待可能依次为 0.7、1.8、1.2 秒。
    """
    return wait_random_exponential(
        multiplier=base,
        max=cap
    )


# ===== 练习 5：连续失败触发熔断（Closed → Open） =====
class CircuitBreaker:
    """记录同一个下游服务的调用结果。时间单位为秒。"""

    def __init__(self, failure_threshold: int = 3, recovery_timeout: float = 30):
        """创建熔断器。例如 CircuitBreaker(2, 10) 表示连续失败 2 次后冷却 10 秒。"""
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = "closed"
        self.failure_count = 0
        self.opened_at: float | None = None

    def record_result(self, success: bool, now: float) -> None:
        """
        每次实际调用结束后，记录这一次的结果。直接更新 self 上的属性。
        练习 5：在 closed 状态，成功会中断连续失败，失败则累计。
        连续失败达到阈值时，切换到 "open"，并记录此刻的 now。
        例如阈值为 2，在第 4 秒、第 9 秒连续失败后，
        (state, failure_count, opened_at) 应为 ("open", 2, 9)。

        练习 7：在 half_open 状态，试探成功就恢复初始状态。
        试探失败则立即重新熔断，保留原失败计数，从试探失败时重新计时。
        例如第 42 秒试探失败，冷却 30 秒，最早第 72 秒可以再次试探。
        """
        if self.state == "half_open":
            if success:
                self.failure_count = 0
                self.opened_at = None
                self.state = "closed"
            else:
                self.state = "open"
                self.opened_at = now
            return

        if success:
            self.failure_count = 0
            return
        self.failure_count += 1

        if self.failure_count >= self.failure_threshold:
            self.state = "open"
            self.opened_at = now

    # ===== 练习 6：冷却结束后放行一次试探（Open → Half-Open） =====
    def allow_request(self, now: float) -> bool:
        """
        在调用下游服务之前判断是否放行。now 的单位为秒。
        "closed" 正常放行。"open" 冷却期间拒绝，拒绝不会重置冷却时间。
        冷却刚好结束或已结束时，放行第一个请求并切换到 "half_open"。
        "half_open" 表示试探尚未返回，此时拒绝其他请求。

        例如第 10 秒熔断，冷却 30 秒，试探结果尚未返回时，
        依次调用 allow_request(39)、allow_request(40)、allow_request(40)
        → False、True、False。
        """
        if self.state == "closed":
            return True
        elif self.state == "open":
            if now >= self.opened_at + self.recovery_timeout:
                self.state = "half_open"
                return True
            return False
        else:
            return False


# ===== 练习 8：获取昵称，服务不可用时降级 =====
def get_nickname(
    breaker: CircuitBreaker, request: Callable[[], str], clock: Callable[[], float]
) -> str:
    """
    clock() 返回当前秒数。模拟的 request() 只会返回昵称或抛出 TimeoutError。
    1. 用当前时间判断是否放行。被拒绝就返回 "匿名用户"，不请求、不记结果。
    2. 放行后，closed 用 fetch_nickname(request) 重试，half_open 只试一次 request()。
    3. 整次查询结束时再读 clock()，只记录一次最终结果。
       成功返回昵称，最终超时返回 "匿名用户"。

    例如正常状态下先超时一次再返回 "小李" → 返回 "小李"，只记录一次成功。
    """
    # 判断是否允许请求
    need_request = breaker.allow_request(clock())
    if not need_request:
        return "匿名用户"

    # 调用用户服务
    try:
        if breaker.state == "closed":
            nickname = fetch_nickname(request)
        else:
            nickname = request()

    # 请求失败
    except TimeoutError:
        breaker.record_result(False, clock())
        return "匿名用户"

    # 请求成功
    breaker.record_result(True, clock())
    return nickname


# ============================================
# 测试代码，不要修改下面内容
# ============================================
if __name__ == "__main__":
    from unittest.mock import Mock, patch

    from tenacity import Retrying

    errors = []
    print("练习 1 · 统计调用次数")
    cases = [
        ("首次成功", [True, False, False], 2, 1),
        ("不允许重试", [False, True], 0, 1),
        ("重试后成功", [False, True, False], 2, 2),
        ("重试次数用完", [False, False, False, False, True], 3, 4),
        ("最后一次成功", [False, False, True], 2, 3),
    ]
    for name, outcomes, max_retries, expected in cases:
        try:
            actual = count_attempts(outcomes, max_retries)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name}，期望 {expected}，实际 {actual!r}")
    print("\n练习 2 · 自动重试")
    retry_cases = [
        ("首次成功", ["小李"], ("小李", 1)),
        ("超时一次后恢复", [TimeoutError(), "小王"], ("小王", 2)),
        ("最后一次恢复", [TimeoutError(), TimeoutError(), "小张"], ("小张", 3)),
        ("一直超时", [TimeoutError("1"), TimeoutError("2"), TimeoutError("3")],
         ("TimeoutError(3)", 3)),
        ("参数错误不重试", [ValueError("参数错误")], ("ValueError(参数错误)", 1)),
    ]
    for name, responses, expected in retry_cases:
        # 多调一次时返回标记，避免错误的重试配置一直触发异常。
        request = Mock(side_effect=[*responses, "多调用了一次"])
        try:
            result = fetch_nickname.retry_with(sleep=lambda seconds: None)(request)
        except Exception as exc:
            result = f"{type(exc).__name__}({exc})"
        actual = (result, request.call_count)
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name}（结果, 次数），期望 {expected}，实际 {actual}")

    print("\n练习 3 · 指数退避（秒）")
    for params, expected in [
        ((3, 1, 20), [3, 6, 12, 20, 20]),
        ((2, 1, 10), [2, 4, 8, 10, 10]),
        ((1, 3, 10), [3, 3, 4, 8, 10]),
    ]:
        delays = []
        try:
            strategy = build_backoff(*params)
            if strategy is None:
                actual = None
            else:
                # 先连续超时，再成功。每次用 append 记录秒数，代替真实睡眠。
                request = Mock(side_effect=[TimeoutError()] * len(expected) + ["成功"])
                run = Retrying(wait=strategy, sleep=delays.append,
                               stop=stop_after_attempt(len(expected) + 1))
                run(request)
                actual = delays
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {params} → {actual}")
        else:
            errors.append(f"❌ {params}，期望 {expected}，实际 {actual}")

    print("\n练习 4 · Full Jitter（秒）")
    for params, fractions, expected in [
        ((1, 10), [0.7, 0.9, 0.3], [0.7, 1.8, 1.2]),
        ((2, 5), [1, 1, 1, 1], [2, 4, 5, 5]),
        ((3, 20), [0, 0, 0], [0, 0, 0]),
    ]:
        try:
            strategy = build_jitter(*params)
            # 固定抽样在区间中的相对位置。0 取下限，1 取上限。
            with patch("tenacity.wait.random.uniform") as draw:
                actual = []
                for attempt, fraction in enumerate(fractions, start=1):
                    draw.side_effect = lambda low, high, f=fraction: low + f * (high - low)
                    actual.append(round(strategy(Mock(attempt_number=attempt)), 6))
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {params} → {actual}")
        else:
            errors.append(f"❌ {params}，期望 {expected}，实际 {actual}")

    print("\n练习 5 · 连续失败触发熔断（状态, 连续失败次数, 熔断时间）")
    breaker_cases = [
        ("首次失败", 3, [(False, 4)], ("closed", 1, None)),
        ("成功打断连续失败", 3, [(False, 4), (False, 9), (True, 10)],
         ("closed", 0, None)),
        ("成功后重新计数", 2, [(False, 1), (True, 3), (False, 6)],
         ("closed", 1, None)),
        ("达到阈值", 3, [(False, 2), (False, 5), (False, 12)], ("open", 3, 12)),
        ("阈值为 1，时间为 0", 1, [(False, 0)], ("open", 1, 0)),
    ]
    for name, threshold, events, expected in breaker_cases:
        try:
            breaker = CircuitBreaker(failure_threshold=threshold)
            for success, now in events:
                breaker.record_result(success, now)
            actual = (breaker.state, breaker.failure_count, breaker.opened_at)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name}，期望 {expected}，实际 {actual}")

    print("\n练习 6 · 是否放行（放行结果, 最终状态）")
    # 每组从全新的熔断器开始。None 表示没有发生过熔断。
    allow_cases = [
        ("正常请求", None, 30, [1, 2], ([True, True], "closed")),
        ("冷却期间", 10, 30, [20, 39], ([False, False], "open")),
        ("恰好满 30 秒", 10, 30, [20, 39, 40], ([False, False, True], "half_open")),
        ("冷却后才来请求", 0, 5, [8], ([True], "half_open")),
        ("试探未返回时不再放行", 10, 30, [40, 40, 41], ([True, False, False], "half_open")),
    ]
    for name, opened_at, timeout, times, expected in allow_cases:
        try:
            breaker = CircuitBreaker(failure_threshold=1, recovery_timeout=timeout)
            if opened_at is not None:
                breaker.record_result(False, opened_at)
            results = [breaker.allow_request(now) for now in times]
            actual = (results, breaker.state)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name}，期望 {expected}，实际 {actual}")

    print("\n练习 7 · 试探结果（状态, 失败次数, 熔断时间, 后续放行结果）")
    probe_cases = [
        ("试探成功恢复", 3, True, [43, 44], ("closed", 0, None, [True, True])),
        ("试探失败重新计时", 3, False, [43, 71], ("open", 3, 42, [False, False])),
        ("新冷却期结束只放行一次", 2, False, [71, 72, 72], ("open", 2, 42, [False, True, False])),
    ]
    for name, threshold, success, times, expected in probe_cases:
        try:
            breaker = CircuitBreaker(failure_threshold=threshold, recovery_timeout=30)
            for now in range(11 - threshold, 11):  # 最后一次失败在第 10 秒
                breaker.record_result(False, now)
            if not breaker.allow_request(40) or breaker.state != "half_open":
                raise AssertionError("第 40 秒应进入 half_open 并放行试探")
            breaker.record_result(success, 42)
            # 先保存第 42 秒的状态，避免后续放行改变它。
            snapshot = (breaker.state, breaker.failure_count, breaker.opened_at)
            actual = (*snapshot, [breaker.allow_request(t) for t in times])
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name}，期望 {expected}，实际 {actual}")

    print("\n练习 8 · 降级（昵称, 请求次数, 记账次数, 状态, 失败次数, 熔断时间）")
    fallback_cases = [
        ("熔断中直接降级", "open", 20, ["小李"],
         ("匿名用户", 0, 0, "open", 1, 10)),
        ("已有试探时不干扰它", "half_open", 41, ["小李"],
         ("匿名用户", 0, 0, "half_open", 1, 10)),
        ("重试成功只记一次", "closed", 1, [TimeoutError(), "小李"],
         ("小李", 2, 1, "closed", 0, None)),
        ("重试耗尽从结束时计时", "closed", 1, [TimeoutError()] * 3,
         ("匿名用户", 3, 1, "open", 1, 7)),
        ("试探成功恢复", "open", 40, ["小张"],
         ("小张", 1, 1, "closed", 0, None)),
        ("试探超时不重试", "open", 40, [TimeoutError(), "不应读取"],
         ("匿名用户", 1, 1, "open", 1, 42)),
    ]
    for name, initial, start, replies, expected in fallback_cases:
        try:
            breaker = CircuitBreaker(failure_threshold=1, recovery_timeout=30)
            if initial != "closed":
                breaker.record_result(False, 10)
            if initial == "half_open":
                breaker.allow_request(40)
            request = Mock(side_effect=replies)
            # 每次实际请求耗时 2 秒，不真实等待。
            def clock() -> float:
                """模拟时钟。例如从 40 秒开始，调用 1 次后读到 42 秒。"""
                return start + request.call_count * 2

            with patch.object(fetch_nickname.retry, "sleep"), patch.object(
                breaker, "record_result", wraps=breaker.record_result
            ) as recorded:
                nickname = get_nickname(breaker, request, clock)
                actual = (nickname, request.call_count, recorded.call_count,
                          breaker.state, breaker.failure_count, breaker.opened_at)
        except Exception as exc:
            actual = f"{type(exc).__name__}: {exc}"
        if actual == expected:
            print(f"✅ {name}")
        else:
            errors.append(f"❌ {name}，期望 {expected}，实际 {actual}")

    if errors:
        print(f"有 {len(errors)} 个测试没通过")
        for error in errors:
            print(error)
    else:
        print("🎉 全部通过！29 练习 1–8 完成 ✅")
