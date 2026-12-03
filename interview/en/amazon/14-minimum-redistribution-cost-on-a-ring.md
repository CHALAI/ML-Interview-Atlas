# Amazon Interview Prep · 14 Minimum Inventory Redistribution Cost on a Ring

[Related practice and self-checks](../study/01-algorithms.md#sliding-windows-runs-and-rings)

**SWE / MLE · Medium · Online assessment.** Based on an interview report dated 2026-06-09. Given at least one warehouse and a nonnegative integer stock count for each warehouse, moving one item across one edge between adjacent warehouses costs 1. Choose one direction for the entire operation and bring every warehouse to the average stock count at minimum cost. The problem guarantees that the total stock is divisible by the number of warehouses.

## Conservation Determines the Flow Across Each Edge

Let `avg` be the average stock count and `d[i] = products[i] - avg` be warehouse `i`'s surplus. Write `P[i] = d[0] + … + d[i]`. The final prefix sum is zero. On a line, cut any edge between adjacent warehouses. The net surplus on the left is exactly the net amount that must leave the left side across that edge. If moves can go in either direction, the minimum number of moves is the sum of `abs(P[i])` over the first `n-1` prefix sums.

A ring adds one edge. Number the warehouses clockwise and let `F[i]` be the number of items moved from `i` to `i+1`, with indices modulo `n`. At warehouse `i`, outflow minus inflow must equal `d[i]`, so `F[i] - F[i-1] = d[i]` and therefore `F[i] = c + P[i]`. Every flow must be nonnegative. The smallest feasible `c` is `-min(P)`. Increasing `c` further raises the cost on every edge.

- **Clockwise.** The flow on each edge is `P[i] - min(P)`, and the total cost is `sum(P) - n * min(P)`.
- **Counterclockwise.** Reverse transport along the same edges, which flips the surplus sign in the conservation equation. The flow on each edge is `max(P) - P[i]`, and the total cost is `n * max(P) - sum(P)`.

For either direction, an optimal flow has at least one edge with zero flow. Cut the ring at such an edge and visit each warehouse in the direction of transport, starting just after the cut. After receiving its items from upstream, each warehouse keeps `avg` items and sends the rest onward as prescribed by the flow.

## Scan the Prefix Sums Once

Track the sum, minimum, and maximum of the prefix sums. All three can start at zero because the final prefix sum is zero. Each direction has `n` edges.

```python
def minimum_redistribution_cost(products: list[int]) -> int:
    n = len(products)
    if n == 0 or any(count < 0 for count in products):
        raise ValueError("expected a nonempty list of nonnegative counts")
    avg, remainder = divmod(sum(products), n)
    if remainder:
        raise ValueError("the total must be divisible by the warehouse count")

    prefix = total = low = high = 0
    for count in products:
        prefix += count - avg
        total += prefix
        low = min(low, prefix)
        high = max(high, prefix)

    clockwise = total - n * low
    anticlockwise = n * high - total
    return min(clockwise, anticlockwise)


assert minimum_redistribution_cost([1, 11, 1, 1, 1]) == 20
assert minimum_redistribution_cost([0, 2, 1]) == 1
assert minimum_redistribution_cost([3, 3, 3]) == 0
assert minimum_redistribution_cost([42]) == 0
assert minimum_redistribution_cost([0, 2, 2, 0]) == 4
```

The first example has prefix sums `[-2, 6, 4, 2, 0]` and costs 20 in either direction. The second has prefix sums `[-1, 0, 0]` and costs 2 clockwise and 1 counterclockwise. Time is `O(n)` and extra space is `O(1)`.

**Follow-up on mixing directions.** If each edge can choose its direction independently, conservation still gives the signed net flow `F[i] = c + P[i]`. The cost becomes `Σ|c + P[i]|`, minimized at `c = -median(P)`. For `[0, 2, 2, 0]`, the two warehouses with a surplus each send one item in opposite directions, for a total cost of 2. Requiring one direction throughout raises the minimum to 4.

See the previous question, [13 · Implementing InfoNCE in PyTorch from Scratch](13-handwritten-infonce-pytorch.md).
