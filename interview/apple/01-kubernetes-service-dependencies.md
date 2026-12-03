# Apple 面试备考 · 01 Kubernetes 服务过滤与依赖链

[同类练习与自测](../study/01-algorithms.md#图遍历和依赖)

**MLE / Infra Eng / SWE · Medium · onsite coding**。材料标为单次报告，日期为 2026-05-14。

练习用一个按字符串服务 ID 索引的快照。每条记录有 `attrs`、`status` 和 `depends_on`。第一问筛出匹配全部指定属性的服务 ID，空过滤条件匹配全部记录。第二问给定起点和方向，返回可达服务的状态、遍历边、缺失依赖和回边。查链前确认方向，`api → db` 表示 API 依赖数据库。查 `api` 的上游沿原边走，查 `db` 的下游则沿反边找受影响的服务。真实环境里可以用 `namespace/name` 作单集群唯一 ID，服务依赖和健康状态要明确各自的数据来源。原生 Service 对象用于访问后端端点。[Kubernetes Service 文档](https://kubernetes.io/docs/concepts/services-networking/service/)

## Python 实现

迭代 DFS 同时跟踪**已经发现的节点**和**还在当前 DFS 路径上的节点**。只有指向当前路径的边才报告为回边。两条路径都到达同一依赖属于正常共享，不能据此判环。结果包含起点。查询不存在的起点时抛出异常，遇到缺失的依赖 ID 时在报告里记录。查下游时，`edges` 中的边跟随遍历方向，而 `missing_dependencies` 始终记录原始的「服务、缺失依赖」。

```python
def filter_services(services, wanted):
    matches = []
    for name, record in services.items():
        attrs = record.get("attrs", {})
        if all(key in attrs and attrs[key] == value for key, value in wanted.items()):
            matches.append(name)
    return matches


def dependency_status(services, start, direction="upstream"):
    if start not in services:
        raise KeyError(start)

    dependencies = {
        name: tuple(dict.fromkeys(record.get("depends_on", ())))
        for name, record in services.items()
    }
    if direction == "upstream":
        steps = dependencies
    elif direction == "downstream":
        steps = {name: [] for name in services}
        for name, deps in dependencies.items():
            for dep in deps:
                if dep in steps:
                    steps[dep].append(name)
    else:
        raise ValueError("direction must be upstream or downstream")

    statuses = {start: services[start].get("status", "unknown")}
    active = {start}
    edges, back_edges = [], []
    stack = [(start, iter(steps[start]))]

    while stack:
        name, children = stack[-1]
        child = next(children, None)
        if child is None:
            active.remove(name)
            stack.pop()
        elif child in services:
            edges.append((name, child))
            if child in active:
                back_edges.append((name, child))
            elif child not in statuses:
                statuses[child] = services[child].get("status", "unknown")
                active.add(child)
                stack.append((child, iter(steps[child])))

    missing = [(name, dep) for name in statuses
               for dep in dependencies[name] if dep not in services]
    return {"statuses": statuses, "edges": edges,
            "missing_dependencies": missing, "back_edges": back_edges}


snapshot = {
    "api": {"attrs": {"team": "apps"}, "depends_on": ["db", "cache", "auth"]},
    "db": {"status": "degraded", "depends_on": ["cache"]},
    "cache": {"status": "ready"},
}
assert filter_services(snapshot, {"team": "apps"}) == ["api"]
assert filter_services(snapshot, {}) == ["api", "db", "cache"]
report = dependency_status(snapshot, "api")
assert report["statuses"] == {"api": "unknown", "db": "degraded", "cache": "ready"}
assert report["missing_dependencies"] == [("api", "auth")]
assert report["back_edges"] == []
downstream = dependency_status(snapshot, "cache", "downstream")
assert set(downstream["statuses"]) == set(snapshot)
assert set(downstream["edges"]) == {("cache", "api"), ("cache", "db"), ("db", "api")}
assert downstream["missing_dependencies"] == [("api", "auth")]
snapshot["cache"]["depends_on"] = ["api"]
assert dependency_status(snapshot, "api")["back_edges"] == [("cache", "api")]
assert dependency_status({"self": {"depends_on": ["self"]}}, "self")["back_edges"] == [
    ("self", "self")
]
```

设有 `V` 个服务、`E` 条依赖记录。建图、遍历和报告合计 `O(V+E)` 时间与空间。用 `F` 个属性过滤全量快照，最坏 `O(VF)`。同一快照被反复查询时可缓存正反邻接表。

**追问。** 若用户只问故障从数据库到 API 的最短影响路径，用反向邻接表做 BFS，记录每个首次到达节点的父节点，再倒推路径。DFS 的首条到达路径取决于邻接表顺序。

## MCP 追问 · 给 Agent 哪些工具？

- `filter_services` 接受命名空间、属性和分页参数，返回匹配 ID。`get_dependency_chain` 接受 ID 和方向，返回节点及边。`summarize_status` 默认只给状态计数、关键异常和少量代表路径，按需再拿明细。
- 为只读工具定义输入和输出 schema。结果附 `observed_at`、数据来源、`truncated` 和适用时的 `next_cursor`。分别表示「快照里缺失」「状态未知」和「本次输出已截断」。只扫了一部分时，也要标明计数范围。
- 在服务端按调用者权限限定可见的集群和命名空间。按服务 ID 去重，默认返回异常和摘要，再让调用者选择级别与结果上限。[MCP Tools 规范](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
