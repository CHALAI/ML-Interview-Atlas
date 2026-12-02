# Amazon 面试备考 · 10 组织树薪资汇总

**MLE · Medium · 现场编码、终轮**。材料为 2026-06-27 的一则面试记录。开写前问清楚平均工资是只算直属下属，还是算整棵子树里的下属，以及是否计入经理本人。

## 两问用同一张组织图

练习约定每条记录为 `(员工 ID, 经理 ID, 工资)`，工资用整数单位。经理 ID 为 `None` 的员工是根，可以有多个根。第一问只比较有直属下属的经理，平均数并列时取 ID 字典序最小者，没有候选返回 `None`。第二问算所有层级的下属，排除经理本人。没有下属返回 `None`，未知员工 ID 抛出 `KeyError`。

第一问对每位经理的直属下属求和并计数。第二问后序遍历组织树，每个节点向上返回自身和所有下属的工资总额及人数，最终扣除经理本人的工资和一个名额。合并不同分支时累加总额与人数，最后做一次除法。

```python
from fractions import Fraction


def salary_summary(records: list[tuple[str, str | None, int]]):
    salary = {}
    for employee, _, pay in records:
        if employee in salary:
            raise ValueError(f"duplicate employee: {employee}")
        salary[employee] = pay

    reports = {}
    for employee, manager, _ in records:
        if manager is None:
            continue
        if manager not in salary:
            raise ValueError(f"unknown manager: {manager}")
        reports.setdefault(manager, []).append(employee)

    def direct_rank(manager):
        children = reports[manager]
        direct_total = sum(salary[child] for child in children)
        return -Fraction(direct_total, len(children)), manager

    best_manager = min(reports, key=direct_rank, default=None)

    visiting = set()
    totals = {}

    def subtree(employee):
        if employee in totals:
            return totals[employee]
        if employee in visiting:
            raise ValueError(f"reporting cycle at: {employee}")
        visiting.add(employee)
        total, count = salary[employee], 1
        for child in reports.get(employee, ()):
            child_total, child_count = subtree(child)
            total += child_total
            count += child_count
        visiting.remove(employee)
        totals[employee] = (total, count)
        return totals[employee]

    descendants = {}
    for employee in salary:
        total, count = subtree(employee)
        descendants[employee] = total - salary[employee], count - 1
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
```

在这个例子里，B 分支的均值是 62.5，C 分支是 80。把两个均值各占一半会得到 71.25，按实际人数加权才得到 66。

`Fraction` 让第一问用精确分数比较。遍历从所有员工的记录发起，能识别没有根的环，自我汇报也是环。用缓存保证每个节点及汇报关系只汇总一次，通常按固定宽度工资计为 `O(N)` 时间和空间，预处理后查询平均值为 `O(1)`。很深的汇报链可用显式栈做后序遍历，避免 Python 递归深度限制。

上一题见 [09 · 手写 Sigmoid、Softmax 与 Attention](09-handwrite-sigmoid-softmax-attention.md)。
