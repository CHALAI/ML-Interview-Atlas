# Apple Interview Prep · 01 Kubernetes Service Filtering and Dependency Chains

[Related practice and self-checks](../study/01-algorithms.md#graph-traversal-and-dependencies)

**MLE / Infra Eng / SWE · Medium · onsite coding**. The source labels this as a single report dated 2026-05-14.

The exercise uses a snapshot keyed by string service IDs. Each record has `attrs`, `status`, and `depends_on`. The first task returns the IDs of services that match all specified attributes. An empty filter matches every record. The second task takes a starting service and a direction and returns the statuses of reachable services, traversal edges, missing dependencies, and back edges. Confirm the direction before following a chain. `api → db` means the API depends on the database. An upstream query from `api` follows the original edges. A downstream query from `db` follows the reverse edges to find the services affected. In a real environment, `namespace/name` can serve as a unique ID within a cluster. Specify where service dependency data and health status each come from. A native Service object provides access to backend endpoints. [Kubernetes Service documentation](https://kubernetes.io/docs/concepts/services-networking/service/)

## Python Implementation

Iterative DFS tracks both **nodes already discovered** and **nodes still on the current DFS path**. It reports an edge as a back edge only if it points to a node on the current path. Two paths can reach the same dependency without forming a cycle. The result includes the starting service. A query for an unknown starting service raises an exception. If a dependency ID is missing, the report records it. For downstream queries, `edges` follows the traversal direction and `missing_dependencies` always stores each service with its missing dependency in the original direction.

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

With `V` services and `E` dependency records, building the graph, traversing it, and generating the report take `O(V+E)` time and space in total. Filtering the entire snapshot against `F` attributes takes `O(VF)` time in the worst case. Cache both the forward and reverse adjacency lists if the same snapshot serves repeated queries.

**Follow-up.** If the user only wants the shortest path by which a database failure can affect the API, run BFS on the reverse adjacency list, record the parent of each node when it is first reached, and trace back to reconstruct the path. With DFS, the first path found depends on the order of the adjacency list.

## MCP Follow-up · Which Tools Should the Agent Get?

- `filter_services` takes a namespace, attributes, and pagination parameters and returns matching IDs. `get_dependency_chain` takes an ID and a direction and returns nodes and edges. By default, `summarize_status` returns only status counts, important anomalies, and a few representative paths. Fetch details on demand.
- Define input and output schemas for the read-only tools. Include `observed_at`, the data source, `truncated`, and `next_cursor` when applicable. Represent a missing snapshot entry, an unknown status, and truncated output as distinct cases. If the scan covers only part of the snapshot, indicate the scope of the counts.
- Enforce the caller’s cluster and namespace permissions on the server. Deduplicate by service ID, return anomalies and summaries by default, and let callers choose the level of detail and the result limit. [MCP Tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
