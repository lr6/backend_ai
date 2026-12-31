# 短链接系统架构

本图展示设计方案。以 3 个 FastAPI Pod 为例，实线表示在线请求，虚线表示按分钟执行的后台任务。

```mermaid
flowchart TB
    browser["浏览器"] -->|"GET /aB3x9K"| svc["Kubernetes Service"]
    svc -->|"选择一个就绪副本"| api["FastAPI × 3 Pod"]
    api -->|"302 · Location · no-store"| browser
    browser -->|"按 Location 发起新请求"| target["目标网站"]
    api -->|"查映射、回填或删除缓存"| cache
    api -->|"有效跳转执行 INCR"| clicks
    api -->|"创建、改址、软删除、缓存未命中时查询"| links

    subgraph r["共享 Redis"]
        cache["短码映射 + TTL"]
        clicks["点击增量"]
        pending["待处理批次"]
        lock["分布式锁"]
        clicks -. "RENAMENX" .-> pending
    end
    task["各 Pod 的定时任务"] -. "抢锁、续期、释放" .-> lock
    task -. "持锁者转移增量" .-> clicks
    pending -. "按原批次 ID 处理或重试" .-> task
    task -. "提交成功后清理" .-> pending
    task -. "提交批次" .-> batches
    subgraph pg["PostgreSQL"]
        batches[("processed_batches")]
        links[("short_links")]
        batches -. "同一事务内仅新批次累加点击" .-> links
    end
```

## 跟着一条短链接走

1. **创建**　POST /links 从 62 个字符中随机取 6 位。数据库用 UNIQUE 约束保证短码唯一，冲突时重新生成。练习 2 的自增 ID 编码用于比较可预测性。
2. **跳转**　先查 Redis，未命中才查 PostgreSQL。只缓存有效映射，缓存不能比链接本身更晚过期。有效访问计数后返回 302，浏览器直接向目标网站发请求。
3. **改址或删除**　先提交 PostgreSQL 事务，再删除对应的映射缓存。旧缓存失效后，下次读取会看到新地址或发现链接已删除。
4. **统计**　锁减少多个任务同时工作的机会。批次 ID 负责重试去重。如果提交后清理前宕机，下一次处理同一批次时跳过累加。若首次登记后没有更新到目标行，回滚整个事务。

## Redis 故障时的取舍

这里假设优先维持跳转。熔断后，各 Worker 在本地限流额度内查询 PostgreSQL，超出额度返回 503。后台统计暂停。此时无法执行 INCR 的新点击可能漏计，批次去重只能保护已经进入处理流程的增量。
