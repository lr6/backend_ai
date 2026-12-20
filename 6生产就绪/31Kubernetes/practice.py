"""
第六阶段 · 31 Kubernetes — 检验练习

从项目根目录运行
.venv/bin/python 6生产就绪/31Kubernetes/practice.py
"""


# ===== 练习 1：模拟副本数量的一次调节 =====
def plan_replicas(desired: int, current: int) -> tuple[str, int]:
    """
    根据目标副本数 desired 和现有副本数 current，返回 (动作, 数量)。
    两个输入都是非负整数。只考虑数量，忽略启动、终止等中间状态。
    动作可选 "create"（创建）、"delete"（删除）、"keep"（保持）。

    例如 plan_replicas(3, 2) → ("create", 1)
         plan_replicas(2, 4) → ("delete", 2)
         plan_replicas(3, 3) → ("keep", 0)
    """
    if current > desired:
        return ("delete", current - desired)
    elif current < desired:
        return ("create", desired - current)
    else:
        return ("keep", 0)


# ===== 练习 2：读出一个 Pod 里的容器名称 =====
def container_names(pod: dict) -> list[str]:
    """
    输入一个 Pod 的配置字典，按 spec.containers 中的顺序返回各容器的 name。
    假设字段齐全，只考虑 spec.containers 里列出的容器。

    例如以下配置 → ["api", "logger"]
    {
        "metadata": {"name": "todo-1"},
        "spec": {
            "containers": [
                {"name": "api", "image": "todo-api:v1"},
                {"name": "logger", "image": "log-agent:v2"},
            ]
        },
    }
    """
    result = []
    for item in pod["spec"]["containers"]:
        result.append(item.get("name"))
    return result


# ===== 练习 3：判断一个 Pod 是否匹配 Service 的选择器 =====
def matches_selector(labels: dict[str, str], selector: dict[str, str]) -> bool:
    """
    labels 是一个 Pod 的标签，selector 是 Service 的非空选择器。
    selector 要求的每个键都存在且值相同才返回 True。Pod 可以有额外标签。
    只判断标签是否匹配，不检查 Pod 是否就绪。

    例如 labels = {"app": "fastapi", "env": "prod"}
    matches_selector(labels, {"app": "fastapi"}) → True
    matches_selector(labels, {"app": "fastapi", "env": "dev"}) → False
    """
    for key, val in selector.items():
        if labels.get(key) != val:
            return False
    return True


# ============================================
# 测试代码，不要修改下面内容
# ============================================
if __name__ == "__main__":
    from pathlib import Path

    import yaml

    errors = []
    for desired, current, expected in [
        (3, 2, ("create", 1)),
        (3, 3, ("keep", 0)),
        (2, 4, ("delete", 2)),
        (5, 0, ("create", 5)),
        (0, 3, ("delete", 3)),
        (0, 0, ("keep", 0)),
    ]:
        case = f"plan_replicas({desired}, {current})"
        actual = plan_replicas(desired, current)
        if actual == expected:
            print(f"✅ {case}")
        else:
            errors.append(f"❌ {case} 期望 {expected!r}，实际 {actual!r}")
    for pod_name, containers, expected_names in [
        ("todo-1", [{"name": "api", "image": "todo-api:v1"}], ["api"]),
        (
            "todo-2",
            [
                {"name": "api", "image": "todo-api:v1"},
                {"name": "logger", "image": "log-agent:v2"},
            ],
            ["api", "logger"],
        ),
        (
            "todo-3",
            [
                {"name": "proxy", "image": "nginx:alpine"},
                {"name": "api", "image": "todo-api:v2"},
                {"name": "metrics", "image": "exporter:v1"},
            ],
            ["proxy", "api", "metrics"],
        ),
    ]:
        pod = {
            "apiVersion": "v1",
            "kind": "Pod",
            "metadata": {"name": pod_name},
            "spec": {"containers": containers},
        }
        case = f"container_names({pod_name})"
        names = container_names(pod)
        if names == expected_names:
            print(f"✅ {case}")
        else:
            errors.append(f"❌ {case} 期望 {expected_names!r}，实际 {names!r}")

    production_api = {"app": "fastapi", "env": "prod"}
    for title, labels, selector, expected_match in [
        ("A", {"app": "fastapi", "env": "prod"}, production_api, True),
        ("B", {"app": "fastapi", "env": "dev"}, production_api, False),
        ("C", {"app": "fastapi", "env": "prod"}, production_api, True),
        ("D", {"app": "redis", "env": "prod"}, production_api, False),
        ("缺少 env", {"app": "fastapi"}, production_api, False),
        ("额外标签", {"app": "fastapi", "env": "prod"}, {"app": "fastapi"}, True),
        ("其他标签名", {"tier": "web"}, {"tier": "worker"}, False),
    ]:
        case = f"matches_selector({title})"
        matched = matches_selector(labels, selector)
        if matched is expected_match:
            print(f"✅ {case}")
        else:
            errors.append(f"❌ {case} 期望 {expected_match!r}，实际 {matched!r}")

    # 练习 4 在 service.yaml 中完成，无需连接集群。
    service_selector = None
    try:
        service = yaml.safe_load(Path(__file__).with_name("service.yaml").read_text())
        spec = service["spec"]
        service_selector = spec.get("selector")
        port = spec["ports"][0]
        for field, actual, expected in [
            ("selector", service_selector, {"app": "todo-api"}),
            ("port", port.get("port"), 9000),
            ("targetPort", port.get("targetPort"), 8000),
        ]:
            if actual == expected:
                print(f"✅ service.yaml {field}")
            else:
                errors.append(f"❌ service.yaml {field} 期望 {expected!r}，实际 {actual!r}")
    except (OSError, yaml.YAMLError, KeyError, IndexError, TypeError, AttributeError) as exc:
        errors.append(f"❌ service.yaml 期望可读取的 Service 配置，实际解析失败 {exc}")

    # 练习 5 复用练习 3 的匹配逻辑，分别检查两个选择器。
    container = None
    try:
        deployment = yaml.safe_load(Path(__file__).with_name("deployment.yaml").read_text())
        deploy_spec = deployment["spec"]
        selector = deploy_spec["selector"]["matchLabels"]
        template = deploy_spec["template"]
        labels = template["metadata"]["labels"]
        container = template["spec"]["containers"][0]
        for field, actual, expected in [
            ("replicas", deploy_spec.get("replicas"), 3),
            ("matchLabels", selector, {"app": "todo-api"}),
            ("Pod 额外标签 env", labels.get("env"), "prod"),
            ("image", container.get("image"), "todo-api:v1"),
            ("containerPort", container["ports"][0].get("containerPort"), 8000),
        ]:
            if actual == expected:
                print(f"✅ deployment.yaml {field}")
            else:
                errors.append(f"❌ deployment.yaml {field} 期望 {expected!r}，实际 {actual!r}")

        for owner, conditions in [
            ("Deployment", selector),
            ("Service", service_selector),
        ]:
            if (
                conditions
                and all(isinstance(v, str) for v in conditions.values())
                and matches_selector(labels, conditions)
            ):
                print(f"✅ {owner} 选中了 Pod 模板")
            else:
                errors.append(f"❌ {owner} 期望匹配 {conditions!r}，实际 Pod 标签 {labels!r}")
    except (OSError, yaml.YAMLError, KeyError, IndexError, TypeError, AttributeError) as exc:
        errors.append(f"❌ 期望可读取的 Deployment 和 Service 配置，实际解析失败 {exc}")

    # 练习 6 检查同一容器的两个 HTTP 探针。
    if isinstance(container, dict):
        for name, period in [("readinessProbe", 5), ("livenessProbe", 10)]:
            probe = container.get(name)
            if not isinstance(probe, dict):
                errors.append(f"❌ {name} 期望在容器下配置探针，实际 {probe!r}")
                continue
            http_get = probe.get("httpGet")
            if not isinstance(http_get, dict):
                errors.append(f"❌ {name}.httpGet 期望 HTTP 配置，实际 {http_get!r}")
                continue
            for field, actual, expected in [
                ("httpGet.path", http_get.get("path"), "/todos"),
                ("httpGet.port", http_get.get("port"), 8000),
                ("periodSeconds", probe.get("periodSeconds", 10), period),
                ("failureThreshold", probe.get("failureThreshold", 3), 3),
            ]:
                if actual == expected:
                    print(f"✅ {name}.{field}")
                else:
                    errors.append(f"❌ {name}.{field} 期望 {expected!r}，实际 {actual!r}")

    if errors:
        print(f"有 {len(errors)} 个测试没通过")
        for error in errors:
            print("  " + error)
    else:
        print("🎉 练习 1–6 全部通过！")
