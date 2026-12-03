# Amazon Interview Prep · 10 Org Chart Salary Aggregation

[Related practice and self-checks](../study/01-algorithms.md#graph-traversal-and-dependencies)

**MLE · Medium · Live coding, final round.** Based on an interview report dated 2026-06-27. Before writing code, ask whether the average salary covers direct reports or all descendants in the org chart, and whether it includes the manager.

## Two Questions About the Same Org Chart

In this exercise, each record is `(employee ID, manager ID, salary)`, with salaries given as integers. An employee with a manager ID of `None` is a root, and there can be multiple roots. The first question considers only managers with direct reports. Break ties on the average by taking the lexicographically smallest ID, and return `None` when there are no candidates. The second question covers reports at every level and excludes the manager. Return `None` for an employee with no reports, and raise `KeyError` for an unknown employee ID.

For the first question, sum and count the direct reports' salaries for each manager. For the second, work up from the leaves. Once a node has received the totals from all its direct reports, pass the salary total and headcount for that branch to its manager. At query time, subtract the manager's own salary and one person from the headcount, then divide once.

```python
from collections import deque
from fractions import Fraction


def salary_summary(records: list[tuple[str, str | None, int]]):
    salary = {}
    for employee, _, pay in records:
        if employee in salary:
            raise ValueError(f"duplicate employee: {employee}")
        salary[employee] = pay

    manager_of = {}
    remaining = dict.fromkeys(salary, 0)
    direct_pay = dict.fromkeys(salary, 0)
    for employee, manager, pay in records:
        if manager is None:
            continue
        if manager not in salary:
            raise ValueError(f"unknown manager: {manager}")
        manager_of[employee] = manager
        remaining[manager] += 1
        direct_pay[manager] += pay

    best_manager = min(
        (manager for manager, count in remaining.items() if count),
        key=lambda manager: (-Fraction(direct_pay[manager], remaining[manager]), manager),
        default=None,
    )

    totals = dict(salary)
    counts = dict.fromkeys(salary, 1)
    ready = deque(employee for employee, count in remaining.items() if count == 0)
    processed = 0
    while ready:
        employee = ready.popleft()
        processed += 1
        manager = manager_of.get(employee)
        if manager is not None:
            totals[manager] += totals[employee]
            counts[manager] += counts[employee]
            remaining[manager] -= 1
            if remaining[manager] == 0:
                ready.append(manager)

    if processed != len(salary):
        raise ValueError("reporting cycle")
    descendants = {
        employee: (totals[employee] - pay, counts[employee] - 1)
        for employee, pay in salary.items()
    }
    return best_manager, descendants


def average_for(descendants, manager):
    total, count = descendants[manager]
    return total / count if count else None


records = [
    ("A", None, 200), ("B", "A", 100), ("C", "A", 80),
    ("D", "B", 40), ("E", "B", 50), ("F", "B", 60),
    ("G", None, 70),
]
best, descendants = salary_summary(records)
assert best == "A"                          # A's direct reports average 90, and B's average 50.
assert descendants["A"] == (330, 5)
assert average_for(descendants, "A") == 66  # B's branch has four people, and C's has one.
assert average_for(descendants, "G") is None

tied = [("B", None, 10), ("A", None, 10), ("x", "B", 7), ("y", "A", 7)]
assert salary_summary(tied)[0] == "A"
assert salary_summary([("A", None, 100)])[0] is None

try:
    salary_summary([("A", "B", 10), ("B", "A", 20), ("C", None, 30)])
except ValueError:
    pass
else:
    raise AssertionError("a disconnected reporting cycle still invalidates the input")
```

In this example, the average for B's branch is 62.5 and the average for C's branch is 80. Weighting the two averages equally gives 71.25. Weighting them by actual headcount gives 66.

`Fraction` gives an exact comparison for the first question. Starting with the leaves, the queue processes every node outside a cycle. If the number of processed nodes is smaller than the number of employees, the graph contains a cycle. This detects cycles disconnected from the valid org chart as well as self-reporting. The algorithm aggregates each node and reporting relationship once. With fixed-width salaries, this is typically counted as `O(N)` time and space, and a query takes `O(1)` after preprocessing. The queue also handles reporting chains longer than Python's recursion limit. [01 · Service Shutdown and Topological Sort](01-service-shutdown-topological-sort.md)

See the previous question, [09 · Implement Sigmoid, Softmax, and Attention from Scratch](09-handwrite-sigmoid-softmax-attention.md).
