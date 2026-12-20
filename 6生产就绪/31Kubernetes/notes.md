# 第六阶段 · 31 Kubernetes

2026-12-20 完成 · [练习与测试](practice.py) · [Deployment](deployment.yaml) · [Service](service.yaml) · [FastAPI](app/app.py)

本章从一个问题开始。Todo API 有三个副本，如果一台服务器突然失联，谁来补齐副本？谁来告诉调用方新 Pod 的地址？最后用本地 Kind 集群验证了 Pod 替换、Service 转发、扩缩容和滚动更新。

## 一、知识点讲解

### 两条关系，分别看管理和访问

```text
管理链  Deployment → ReplicaSet → Pod → 运行 FastAPI 的容器
请求链  集群内客户端 → todo-service:9000 → 就绪的 Pod IP:8000 → FastAPI
```

- **Deployment** 保存期望副本数和 Pod 模板，管理发布。修改模板可以触发滚动更新。
- **ReplicaSet** 补齐或减少它管理的 Pod。Deployment 通过调整不同 ReplicaSet 的规模完成新旧交替。
- **Pod** 是调度的基本单位，有自己的身份和网络环境。同一个 Pod 内的容器共享网络，可以用 localhost 通信。它们可以挂载同一个卷，文件系统不会自动全部共享。
- **Service** 给客户端稳定的入口。控制器根据选择器维护 EndpointSlice，记录后端地址和就绪状态。默认情况下，常规新连接只转发给就绪的后端。没有匹配到 Pod 时，即使 Service 存在也没有可用的目标。

### 从 React 状态理解调谐

React 根据 state 更新 DOM。Kubernetes 的控制器也会持续比较期望状态和实际状态。不同之处在于，控制器需要在异步、可能发生故障的环境中反复观察和调整。

练习 1 将一次调节简化为比较两个整数。期望 5、现有 3 就补 2 个。随后期望变成 2、现有 5 就删 3 个。数量相等时保持。真实控制器还要考虑正在终止的 Pod、可用性和调度条件。

问过「手动建了三个独立 Pod，删掉一个，为什么没自动补建？」三个独立对象没有共同的副本数目标。创建 Deployment 并设置 `replicas: 3`，控制器才有维持三个副本的依据。想停服又保留部署，就把期望数调到 0。只删除受管理的 Pod 会触发补建。

**容器重启和 Pod 补建如何区分？** 同一 Pod 内的容器重启时，通常能看到 RESTARTS 增加。删除受管 Pod 后，替代 Pod 有新的 UID，名字、IP 都可能改变，新容器的重启次数从 0 开始。本章通过名字和 IP 观察到替换。

### Node 到底是不是服务器？为什么 Kind 能在容器里运行 Pod？

节点可以是物理机或虚拟机。在 Mac 上做实验，Docker Desktop 运行 Linux 环境，Kind 用配置了相应权限的容器模拟节点。节点上的 kubelet 管理 Pod，containerd 运行容器。一个节点能承载多个 Pod，具体受资源和调度约束影响。

本次只有一个节点 `todo31-control-plane`，同时运行控制平面与业务 Pod。即使在 Mac 上创建多个 Kind 节点，它们也共享同一台宿主机。Mac 关机后控制平面也停止，无法在这台 Mac 上继续自愈。

课堂推演中，三台机器共六个 Pod，其中一台带两个 Pod 的机器失联。控制平面先检测故障，经过容忍和驱逐等流程后才能补建。若控制平面正常，剩余节点有资源且符合调度条件，最终可以恢复六个运行副本。这里没有实测整机断电，也不能由节点失联推断机器上的进程已立刻停止。

### 一个容器能有多个应用吗？

可以运行多个进程。通常按服务职责拆分，便于独立升级、扩容、观察日志和限制资源。FastAPI 和日志收集器可以作为两个容器放进同一个 Pod，属于紧密协作的 Sidecar 场景。三个这样的 Pod 对应六个容器。

一个容器运行 `uvicorn app:app --workers 4` 时，应用仍是一个，却有四个 Worker。三个单容器副本共有 12 个 Worker，不含管理进程。联系上一章，每个进程各自在内存中限流 100 次，流量均匀时合计可放行 1200 次。共享 Redis 并原子执行检查和计数，才能统一额度。

### 标签与端口如何串起来？

可以用 CSS 选择器类比。元素有 class，Pod 有 labels。新 Pod 一旦携带匹配的标签，就能被选中。下面三处都写了 `app: todo-api`，作用各不相同。

| 文件中的位置 | 谁在使用 | 本章作用 |
|---|---|---|
| Deployment 的 `spec.selector.matchLabels` | Deployment | 定义选择范围，必须匹配自身模板的标签 |
| Deployment 的 `spec.template.metadata.labels` | 新建的 Pod | 同时带有 `app: todo-api` 和 `env: prod` |
| Service 的 `spec.selector` | Service | 选择同命名空间中应接收流量的 Pod |

多个条件同时满足才匹配。只要求 app 时，额外的 env 无影响。如果 Deployment 要求 app 为 todo-api，模板却写 redis，API Server 会拒绝这份不一致的 Deployment。如果只有 Service 写成 todo，Deployment 仍可正常运行，但这个 Service 选不中它们。

本次 `port: 9000` 给集群内客户端使用，`targetPort: 8000` 指向 Pod 中的 Uvicorn。`containerPort` 声明容器使用的端口，实际监听由 [Dockerfile](app/Dockerfile) 的启动命令决定。通过内部 DNS 访问 `http://todo-service:9000/todos` 时，调用方无需跟踪 Pod IP。Mac 宿主机通常无法直接解析此内部名称。

### 发布时新旧副本如何交接？

本次读取到的策略是 RollingUpdate，`maxSurge` 和 `maxUnavailable` 都是 25%。期望副本数为 3 时，前者向上取整为 1，后者向下取整为 0。更新允许额外创建一个副本，同时要求在主动缩减旧副本时保留至少三个可用副本。正在终止的 Pod 可能暂时仍出现在列表里。

| 探针 | 要回答的问题 | 达到失败阈值后的行为 |
|---|---|---|
| readinessProbe | 可以接收流量吗？ | 标记未就绪，默认 Service 停止把常规新连接转给它。恢复后可以重新接流量 |
| livenessProbe | 容器内的程序还活着吗？ | kubelet 终止异常容器，本次 restartPolicy 为 Always，会重启容器 |
| startupProbe | 慢启动完成了吗？ | 启动成功前暂缓另外两种探针。持续失败会触发容器终止，并按策略重启 |

HTTP 探针由 kubelet 向 Pod 发起，200–399 表示成功。本章 v1 的 `/todos` 只返回固定示例数据、版本和 hostname，两种探针都可用它演示。就绪检查间隔 5 秒，存活检查间隔 10 秒，失败阈值均为 3。新容器首次通过就绪检查前不会被当作就绪副本。真实业务应使用轻量接口，尤其要避免把外部数据库故障直接作为存活检查失败的理由。

## 二、练习与纠错全记录

| 练习 | 动手内容 | 检查数 |
|---|---|---:|
| 1 | `plan_replicas` 比较目标和现状，覆盖从零扩容、缩到零和保持零 | 6 |
| 2 | `container_names` 按原顺序提取容器名 | 3 |
| 3 | `matches_selector` 对非空选择器实现 AND 匹配 | 7 |
| 4 | Service 的 selector、port、targetPort | 3 |
| 5 | Deployment 的副本、镜像、端口、标签及两个选择器 | 7 |
| 6 | 两个探针各自的路径、端口、间隔和失败阈值 | 8 |
| 合计 | 练习 1–6 全部通过 | 34 |

### 练习 2 反复遇到同一个 AttributeError

1. 第一次写 `for item in pod.spec` 和 `item.name`。报错 `AttributeError: 'dict' object has no attribute 'spec'`。Python 普通字典按键读取，且 spec 里面还有一层 containers。
2. 改为 `pod.spec.containers` 后，层级找对了，但 Python 仍在 `pod.spec` 处失败。程序还没有进入循环体。
3. 改为 `item.get("name")` 后报错位置没变。排查时看 traceback 指向的第一处失败表达式。只在内存中替换循环头验证，两道练习 9/9 通过，再由本人修改文件复测通过。

```python
result = []
for item in pod["spec"]["containers"]:
    result.append(item.get("name"))
return result
```

先在脑中标类型。pod 是 dict，spec 是 dict，containers 是 list，每个 item 又是 dict。题目保证 name 存在，所以 get 可用。对必填字段也可以用 `item["name"]` 让缺失尽早暴露。

### 练习 3 为什么解包会报错？

原来的 `for val, key in selector` 遍历的是键。第一个键 `"app"` 有三个字符，拆给两个变量就报 `ValueError: too many values to unpack (expected 2)`。若键恰好两个字符，还可能静默拆错。

```python
selector = {"app": "fastapi", "env": "prod"}
list(selector)          # ["app", "env"]
list(selector.items())  # [("app", "fastapi"), ("env", "prod")]
```

第二处风险是 `labels[key]` 在缺少 env 时抛 KeyError。最终用 `for key, val in selector.items()` 并比较 `labels.get(key) != val`。发现不满足立即返回 False，循环结束才返回 True。匹配 A、C，拒绝只满足一个条件的 B、D。7/7 通过。

### 练习 4–6 先明确谁读取哪个字段

- 初次把 `http://todo-service:8080` 的 port 猜成 80，targetPort 3000 判断正确。显式端口 8080 就是客户端入口。换成 9000 和 8000 后判断正确，写入 service.yaml 一次通过。
- 曾问「这里的 selector 是 Deployment 的还是 Service 的？」先看最外层 kind，再看字段路径。手写 deployment.yaml 时保留额外 env 标签，验证两个选择器均匹配。
- 最初以为 Readiness 失败会重启容器。用数据库暂时断线和 FastAPI 进程死锁区分。前者可以暂停流量，后者需要存活检查触发恢复。实查 `/health` 返回 404，`/todos` 返回 200，随后完成两个探针，服务端预检通过。

## 三、集群实战与复现

### 从 Dockerfile 到集群

`kubectl` 类似专用 HTTP 客户端，向 Kubernetes API Server 提交请求。只有客户端而没有可达的集群，就像只有 axios、没有运行的 FastAPI。`kubectl config get-contexts` 用于检查有哪些可用连接。

回顾构建时曾忘记命令。Dockerfile 描述构建步骤，`docker build -t todo-api:v1 .` 给镜像命名并使用当前目录作为构建上下文。`docker run` 基于镜像创建并启动容器。同一镜像在两个临时容器中返回了不同的 hostname 和相同的 v1。

实验使用 Docker Desktop、Kind v0.30.0、Kubernetes v1.34.0 和 kubectl v1.34.1。项目虚拟环境通过 PyYAML 6.0.3 读取配置。下面从项目根目录运行。Kind 工具下载在被 Git 忽略的 `runtime/` 里，若另装了 Kind，可以直接将 `./runtime/kind` 换成 `kind`。

```bash
.venv/bin/python 6生产就绪/31Kubernetes/practice.py
cd 6生产就绪/31Kubernetes
docker build -t todo-api:v1 ./app
./runtime/kind get clusters
# 仅在 todo31 不存在时创建
./runtime/kind create cluster --name todo31 --wait 120s
./runtime/kind load docker-image docker.io/library/todo-api:v1 --name todo31
kubectl --context kind-todo31 apply -f deployment.yaml -f service.yaml
kubectl --context kind-todo31 rollout status deployment/todo-deployment
kubectl --context kind-todo31 get nodes
kubectl --context kind-todo31 get deploy,rs,pods -o wide
kubectl --context kind-todo31 get endpointslice -l kubernetes.io/service-name=todo-service
```

在另一个终端从集群内部请求 Service，可以用响应中的 hostname 识别接收请求的 Pod。

```bash
kubectl --context kind-todo31 exec deployment/todo-deployment -- python -c 'import urllib.request; print(urllib.request.urlopen("http://todo-service:9000/todos", timeout=3).read().decode())'
```

首轮实验使用未加探针的版本。部署刚完成时第一次请求被拒绝，随后查看日志，三个 Uvicorn 均已监听 8000。再发 18 次请求全部成功，三个副本各收到 6 次。无法仅据此区分应用启动耗时与网络规则生效延迟，分布也不保证每次均等。当前归档的 YAML 已包含探针。

### 删除一个 Pod 后发生了什么？

先运行 `kubectl --context kind-todo31 get pods -o wide -w`，在另一个终端用 `kubectl --context kind-todo31 delete pod <练习中的实际名称>` 删除一个副本。watch 同一名字出现多行表示对象状态变化。

| 观察 | 意义 |
|---|---|
| 旧 8gxr9，10.244.0.6，从 Terminating 到 Completed | 旧进程退出，Pod 随后消失 |
| 新 ds962，Pending 时 NODE 由空变为 todo31-control-plane | 完成调度，此时旧 Pod 还未完全退出 |
| ContainerCreating → Running，1/1，10.244.0.8 | 新 Pod 就绪，AGE 约 1 秒，RESTARTS 为 0 |
| EndpointSlice 从 .6 换成 .8 | Service 配置没改，12 次请求中新副本收到 4 次 |

`kubectl get deployments` 的 READY 统计就绪副本和期望副本。UP-TO-DATE 统计符合当前模板的副本，AVAILABLE 表示可用副本。`kubectl get pods` 中的 READY 则是就绪容器数和总数，AGE 表示对象创建至今的时间。

### 3 → 5 → 3 为什么本地文件没变？

执行 `kubectl scale` 前以为本地 YAML 也会自动更新。扩容后实查集群 5/5，新增 fdssl 和 w6r92，文件里仍为 3。就像用 axios 更新后端数据，本地 JS 源文件不会自动改变。

```bash
kubectl --context kind-todo31 scale deployment todo-deployment --replicas=5
kubectl --context kind-todo31 get deployment todo-deployment
grep replicas deployment.yaml
kubectl --context kind-todo31 apply --dry-run=server -f deployment.yaml -o jsonpath='{.spec.replicas}'
kubectl --context kind-todo31 apply -f deployment.yaml
kubectl --context kind-todo31 get deployment todo-deployment
```

预演返回 3，当时集群仍为 5/5。后来正式应用时问「configured 正常吗？」正常。created 表示首次创建，configured 表示已有资源配置发生变化，unchanged 表示无需变更。提交成功和控制器完成调整有时间差，复查确认期望、就绪和可用均为 3。保持外部条件不变，反复应用同一配置会收敛到相同目标，这就是幂等性。

### 同一镜像也能滚动更新

本章始终使用 `todo-api:v1`。添加探针改动了 `spec.template`，所以产生了新的 ReplicaSet。仅调整 replicas 不会创建新模板版本。

```bash
kubectl --context kind-todo31 describe deployment todo-deployment
kubectl --context kind-todo31 get rs
kubectl --context kind-todo31 rollout status deployment/todo-deployment
```

从事件中读到的旧、新 ReplicaSet 目标副本数依次是 `(3,0) → (3,1) → (2,1) → (2,2) → (1,2) → (1,3) → (0,3)`。先创建新 Pod，再缩减旧副本。第一个新 Pod tvxvp 在 19:54:35 创建，19:54:36 启动容器，19:54:37 就绪。旧 ReplicaSet 7ff697df47 保留为 0，新 ReplicaSet 685494dc75 达到 3/3。

### 最后一题实测中，新 Pod 一直不就绪，谁在接请求？

预判正确。只要三个旧副本健康，当前策略就能让它们继续提供服务。在单独的临时命名空间重新部署同一应用，只将新模板的就绪探针路径改为不存在的 `/health`，存活探针仍访问 `/todos`。没有修改原练习部署。

| 观测点 | 结果 |
|---|---|
| 新 Pod gtj6p | Running，READY 0/1，RESTARTS 0，事件显示 HTTP 404 |
| 旧 ReplicaSet | 3 个副本全部就绪 |
| 新 ReplicaSet | 1 个副本，0 个就绪 |
| EndpointSlice | 新 Pod 的 ready 为 false，三个旧 Pod 为 true |
| 对 Service 发起 12 次请求 | 三个旧 Pod 分别处理 5、5、2 次，新 Pod 收到 0 次 |

新副本已占用额外名额，旧副本再减少一个就达不到 3 个可用副本。因此这轮发布无法继续推进。更新停滞不等于自动回滚，需要修正探针或回滚有问题的模板。实验结束后清理了临时命名空间，原练习部署仍正常运行。

## 四、踩坑速查

| 写法或判断 | 现象 | 修正 |
|---|---|---|
| `pod.spec.containers` | AttributeError | 普通字典用 `pod["spec"]["containers"]` |
| `for val, key in selector` | 解包字符串键触发 ValueError | `for key, val in selector.items()` |
| `labels[key]` 读取可选标签 | 缺少键可能触发 KeyError | 标签值为字符串时可用 `labels.get(key)` |
| Service 用 todo，Pod 用 todo-api | 有 Pod 却选不到后端 | 对照 selector 与 template.labels，查 EndpointSlice |
| 探针访问 Service 的入口端口 | 可能连接被拒绝 | 直接检查 Pod 监听的 8000 |
| 把 `Running` 当作就绪 | 容器运行但 READY 仍为 0/1 | 看 READY 和 `kubectl describe pod` 中的探针事件 |
| 把 `configured` 当作发布完成 | 控制器可能还在替换 Pod | 看 `rollout status` 和 READY |
| 把 `scale` 当作编辑文件 | 下次 apply 改回文件中的副本数 | 需要持久修改目标时同步维护 YAML |
| 用 liveness 监测外部数据库 | 下游故障可能引发集中重启 | 区分暂时不接流量与进程需要重启 |
