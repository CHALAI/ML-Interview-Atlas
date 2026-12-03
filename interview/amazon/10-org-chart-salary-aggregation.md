# Amazon 面试备考 · 10 组织树薪资汇总

[同类练习与自测](../study/01-algorithms.md#图遍历和依赖)

**MLE · Medium · 现场编码、终轮**。材料为 2026-06-27 的一则面试记录。开写前问清楚平均工资是只算直属下属，还是算整棵子树里的下属，以及是否计入经理本人。

## 两问用同一张组织图

练习约定每条记录为 `(员工 ID, 经理 ID, 工资)`，工资用整数单位。经理 ID 为 `None` 的员工是根，可以有多个根。第一问只比较有直属下属的经理，平均数并列时取 ID 字典序最小者，没有候选返回 `None`。第二问算所有层级的下属，排除经理本人。没有下属返回 `None`，未知员工 ID 抛出 `KeyError`。

第一问对每位经理的直属下属求和并计数。第二问从叶子往上处理，每个节点等所有直属下属的汇总到齐后，再将本分支的工资总额和人数交给它的经理。查询时扣除经理本人的工资和一个名额，最后做一次除法。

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
assert best == "A"                          # 直属均值为 90，B 的直属均值为 50。
assert descendants["A"] == (330, 5)
assert average_for(descendants, "A") == 66  # B 分支有 4 人，C 分支只有 1 人。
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

在这个例子里，B 分支的均值是 62.5，C 分支是 80。把两个均值各占一半会得到 71.25，按实际人数加权才得到 66。

`Fraction` 让第一问用精确分数比较。叶子队列会处理森林中的每个无环节点。处理数少于员工数时，图中存在环，包括与正常组织树断开的环或自我汇报。每个节点及汇报关系只汇总一次，通常按固定宽度工资计为 `O(N)` 时间和空间，预处理后查询平均值为 `O(1)`。队列也能处理超过 Python 递归深度限制的汇报链。 [01 · 服务下线与拓扑排序](01-service-shutdown-topological-sort.md)

上一题见 [09 · 手写 Sigmoid、Softmax 与 Attention](09-handwrite-sigmoid-softmax-attention.md)。
