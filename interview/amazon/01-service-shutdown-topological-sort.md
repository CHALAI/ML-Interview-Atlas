# Amazon 面试备考 · 01 服务下线与拓扑排序

[同类练习与自测](../study/01-algorithms.md#图遍历和依赖)

**MLE / SWE · Medium · 电面、现场编码**。材料标为高频，最近记录为 2026-08-16。

## 服务下线会影响谁？

每条 `(consumer, dependency)` 表示前者必须依赖后者。给定一批已下线的服务，返回因此不可用的直接和间接依赖方。练习里的依赖是硬依赖，任一依赖不可用就会触发下线。结果用集合，排除最初下线的服务。开写前用例子确认边方向、服务是否有备用依赖、是否保证无环，以及是否要把初始服务也算进结果。

例如 API 和 worker 都依赖数据库，dashboard 又使用 API 和 worker。数据库下线后，应返回 API、worker、dashboard。把边存成 `dependency → consumer`，从下线集合跑多源 BFS。服务第一次入队时记进 `seen`，两条依赖链汇合时也只处理一次。

```python
from collections import deque


def build_dependents(edges: list[tuple[str, str]]) -> dict[str, list[str]]:
    dependents: dict[str, list[str]] = {}
    for consumer, dependency in edges:
        dependents.setdefault(dependency, []).append(consumer)
    return dependents


def shutdown_impact(
    dependents: dict[str, list[str]], shutdown: set[str]
) -> set[str]:
    seen = set(shutdown)
    queue = deque(shutdown)
    while queue:
        failed = queue.popleft()
        for consumer in dependents.get(failed, ()):
            if consumer not in seen:
                seen.add(consumer)
                queue.append(consumer)
    return seen - shutdown


edges = [("api", "db"), ("worker", "db"),
         ("dashboard", "api"), ("dashboard", "worker")]
dependents = build_dependents(edges)
assert shutdown_impact(dependents, {"db"}) == {"api", "worker", "dashboard"}
assert shutdown_impact(dependents, {"db", "api"}) == {"worker", "dashboard"}
assert shutdown_impact(dependents, set()) == set()
assert shutdown_impact(dependents, {"dashboard"}) == set()
```

若反向索引已建好，每次查询只扫描从初始下线服务可达的 `V_a` 个节点及其出边 `E_a`，时间 `O(V_a + E_a)`、查询额外空间 `O(V_a)`。从边列表构建索引还要扫描一次所有边。BFS 有 `seen`，即使输入含环也能结束并给出可达影响范围。

## 追问一 · 给出一个合法的课程顺序

顺序需要覆盖所有课程，包括孤立节点。练习假定关系两端都在 `courses` 中。保持 `先修课 → 后续课` 的边方向，统计每个节点的入度。把零入度节点入队，每取出一门课，就给它的后续课减入度，减到零才入队。取出的顺序满足先修约束。重复边在建表和扣减时都按同一口径处理。

```python
def course_order(
    courses: list[str], prerequisites: list[tuple[str, str]]
) -> list[str] | None:
    # prerequisites 中每对元素是 (课程, 先修课)。
    indegree = dict.fromkeys(courses, 0)
    for course, _ in prerequisites:
        indegree[course] += 1

    dependents = build_dependents(prerequisites)
    ready = deque(course for course, count in indegree.items() if count == 0)
    order = []
    while ready:
        course = ready.popleft()
        order.append(course)
        for successor in dependents.get(course, ()):
            indegree[successor] -= 1
            if indegree[successor] == 0:
                ready.append(successor)

    return order if len(order) == len(indegree) else None


order = course_order(["a", "b", "c"], [("b", "a"), ("b", "a")])
assert order is not None and set(order) == {"a", "b", "c"}
assert order.index("a") < order.index("b")
assert course_order(["a", "b", "c"], [("a", "b"), ("b", "a"), ("c", "b")]) is None
```

Kahn 的时间和额外空间都是 `O(V + E)`。只问能否修完时，检查取出的节点数是否等于课程数。另一种写法是三色 DFS 检测环并在无环时反转完成顺序。

## 追问二 · 返回环上的课程

先确认要**一个环**还是**所有位于任意环的课程**。找一个环时，用三色 DFS 和父指针，发现指向当前递归栈上祖先的边时重建环。找所有环上课程时，求强连通分量，收集所有大小大于 1 的分量，以及有自环的单点分量。

用 `A → B → A` 加上 `B → C` 自测。Kahn 会剩下 A、B、C，其中 C 是被环阻塞的后续课，环上只有 A、B。

下一题见 [02 · AI 助手辅助的仓库修复](02-ai-assistant-repo-bug-fix.md)。
