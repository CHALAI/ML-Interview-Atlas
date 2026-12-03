# Amazon Interview Prep · 01 Service Shutdown and Topological Sort

[Related practice and self-checks](../study/01-algorithms.md#graph-traversal-and-dependencies)

**MLE / SWE · Medium · Phone screen and live coding.** The source material lists this as a frequent question, with the latest report dated August 16, 2026.

## Which services does a shutdown affect?

Each pair `(consumer, dependency)` means the consumer needs the dependency to run. Given a set of services that have shut down, return the services that become unavailable as a direct or indirect result. Dependencies in this exercise are mandatory. A service shuts down if any of its dependencies becomes unavailable. Return a set that excludes the services that were already down. Use an example to confirm edge direction, whether a service can use a fallback dependency, whether the graph is guaranteed to be acyclic, and whether the result should include the initial services.

For example, the API and the worker both depend on the database, and the dashboard uses the API and the worker. A database shutdown should return the API, the worker, and the dashboard. Store edges as `dependency → consumer` and run a multi-source BFS from the initial shutdown set. Add a service to `seen` when it first enters the queue, so that two converging dependency chains lead to a single visit.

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

With the reverse index built, each query scans the `V_a` vertices reachable from the initial shutdown set and their `E_a` outgoing edges. The query takes `O(V_a + E_a)` time and `O(V_a)` extra space. Building the index from the edge list requires a pass over all edges. The `seen` set lets BFS terminate and return all reachable affected services even when the input contains a cycle.

## Follow-up 1 · Return a valid course order

The order must cover every course, including isolated vertices. This exercise assumes that both ends of every prerequisite pair appear in `courses`. Store edges in the `prerequisite → successor` direction and compute each vertex's in-degree. Enqueue vertices with an in-degree of zero. Each time you remove a course, decrement the in-degree of every successor and enqueue each one when its in-degree reaches zero. The order of removal satisfies the prerequisite constraints. Count and decrement duplicate edges consistently.

```python
def course_order(
    courses: list[str], prerequisites: list[tuple[str, str]]
) -> list[str] | None:
    # Each pair in prerequisites is (course, prerequisite).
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

Kahn's algorithm uses `O(V + E)` time and extra space. To check whether all courses can be completed, test whether the number of vertices removed equals the number of courses. Another approach uses three-color DFS to detect cycles and reverses the finish order if the graph is acyclic.

## Follow-up 2 · Return the courses on a cycle

Confirm whether the interviewer wants **one cycle** or **every course that belongs to any cycle**. To find one cycle, use three-color DFS with parent pointers. Reconstruct the cycle when an edge points to an ancestor on the current recursion stack. To find all courses on cycles, compute the strongly connected components and collect every component of size greater than one and every singleton with a self-loop.

Test with `A → B → A` and `B → C`. Kahn's algorithm leaves A, B, and C. The cycle blocks the downstream course C, and only A and B belong to the cycle.

Next exercise → [02 · AI-Assisted Repository Debugging](02-ai-assistant-repo-bug-fix.md).
