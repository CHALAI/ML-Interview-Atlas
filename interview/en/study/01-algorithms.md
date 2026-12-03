# Algorithms and Data Structures

[Study guide](README.md) · [简体中文](../../study/01-algorithms.md)

Start with graph traversal. For each topic, try the first core problem and then attempt the transfer exercise. Refer to the other notes in the group when you encounter an unfamiliar operation. Before optimizing, write a brute-force check for tiny inputs. When you review, name the state or invariant in one sentence and give an input for which it would fail.

## Graph Traversal and Dependencies

**Core order** · [Number of Islands](../google/03-number-of-islands.md) → [Multi-Source BFS](../google/14-multi-source-bfs.md) → [Service Shutdown Propagation](../amazon/01-service-shutdown-topological-sort.md)

**Extra practice** · [Kubernetes Service Dependencies](../apple/01-kubernetes-service-dependencies.md) → [Org Chart Salary Aggregation](../amazon/10-org-chart-salary-aggregation.md)

In Number of Islands, mark nodes as visited as soon as you discover them. With unit-length edges, enqueue all sources first so the first visit establishes the shortest distance. In a dependency graph, establish edge direction before finding downstream impacts, processing services in dependency order, or rolling up `(sum, headcount)` from a subtree.

**Try it.** Both `api` and `worker` depend on `db`, and `web` depends on both `api` and `worker`. List the services affected when `db` goes down and give one valid startup order. In an open `2×2` grid, start at the top left and bottom right simultaneously and find every cell's distance to its nearest source.

<details>
<summary>Check your result</summary>

The affected set is `{api, worker, web}`. Enqueue `web` once. One valid startup order is `db, api, worker, web`. The grid distances are `[[0, 1], [1, 0]]`.

</details>

## Time Boundaries and Interval Queries

**Core order** · [Interval Scheduling](../google/01-interval-scheduling.md) → [Counting Recent Ad Clicks](../amazon/06-recent-ad-click-counter.md)

**Extra practice** · [Key-Value Store with Snapshots](../apple/13-snapshot-map.md) → [Maximum Money in K Consecutive Bags](../amazon/03-max-money-k-consecutive-bags.md)

A meeting in `[s,e)` frees its room at `e`. The click window `(now-W,now]` excludes its left endpoint. Write the boundaries before choosing a data structure. Variable-length click queries count events between two upper bounds, snapshot queries find the latest version at or before one bound, and the bag problem subtracts prefix sums at two coordinates.

**Try it.** Record setting writes `(1, off), (3, draft), (3, on), (8, off)` in that order and click times `[1,3,3,8]`. The initial setting is `unset`. Each `(now,W)` query returns the latest setting at `now` and the click count in `(now-W,now]`. Try `(0,2), (3,2), (7,4), (8,5)`.

<details>
<summary>Check your result</summary>

The results are `(unset,0), (on,2), (on,0), (off,1)`. Keep only the last setting written at each version. Count clicks with the same timestamp separately.

</details>

## Sliding Windows, Runs, and Rings

**Core order** · [Range Duplicate Queries](../google/13-range-duplicate-check.md) → [Sum of Good Subarrays](../google/11-sum-good-subarrays.md)

**Extra practice** · [Splitting a Circular Necklace](../google/10-necklace-equal-halves.md) → [Inventory Redistribution on a Ring](../amazon/14-minimum-redistribution-cost-on-a-ring.md)

For both core problems, ask how far left you can extend a subarray ending at the current position. In the uniqueness problem, the last occurrence of a value advances the window. In the good-subarray problem, a change in the step ends the previous run. On a ring, identify whether you need a fixed-length window count or the flow across each edge.

**Try it.** For `[1,2,1,2]`, write the left endpoint of the longest distinct window ending at each index. Then list the singletons and every longer subarray whose adjacent differences are all `+1` or all `-1`. Add their element sums.

<details>
<summary>Check your result</summary>

The left endpoints are `[0,0,1,2]`. There are four singletons and three length-two good subarrays. The total is `6 + 3×3 = 15`. Every longer subarray changes direction.

</details>

## Top K, Selection, and Greedy Algorithms

**Core order** · [Top-K Frequent Keys in Logs](../google/05-top-k-frequent.md) → [Kth Largest Element](../tiktok/03-kth-largest-quickselect.md)

**Extra practice** · [Maximum Catch from Diminishing-Return Ponds](../tiktok/04-decaying-fishing-ponds.md)

Count the keys first, then determine whether the output is K keys or the frequency at rank K. A min-heap retains the best K candidates so far. Quickselect continues in the partition containing the target rank. For the fishing problem, use a heap to check the greedy choice hour by hour. Then sum an entire tier of yields in one step.

**Try it.** Given `[a,b,a,c,b,a,c]`, use counts and a min-heap to find any two most frequent keys. Use quickselect to find the second-largest frequency. State how ties work and use sorting to verify both answers.

<details>
<summary>Check your result</summary>

The counts are `a:3, b:2, c:2`. Either `{a,b}` or `{a,c}` is valid, and the second-largest frequency is `2`. Tied elements still occupy separate ranks.

</details>

## Updating State and Rewiring Pointers

**Core** · [MinStack, MaxStack, and Streaming Median](../tiktok/06-stacks-and-streaming-median.md)

**Extra practice** · [Reverse Nodes in K-Group](../tiktok/02-reverse-nodes-k-group.md)

Check the structure's invariants after each update. The two heaps must stay balanced by their live element counts, and stale roots must be cleared before a median read. Before reversing a linked-list group, save the head of the next group. Check that each original node still appears exactly once.

**Try it.** Insert `[4,1,3,4,2]` and remove the second `4` you inserted. Find the median before and after removal. Build a linked list from the original input and reverse it in groups of `k=3`, trying both policies for the partial tail.

<details>
<summary>Check your result</summary>

The median changes from `3` to `2.5`. Leaving the tail alone gives `[3,1,4,4,2]`. Reversing it gives `[3,1,4,2,4]`. The two nodes with value `4` retain their distinct identities.

</details>

## Parsing, Validation, and Segmentation

**Core order** · [Decode String](../google/15-decode-string.md) → [Recursive Schema Validation](../amazon/12-recursive-schema-validation.md)

**Extra practice** · [Morse Code and Word Break](../amazon/15-morse-code-word-break.md)

Save the outer state when entering a bracketed expression, and carry the field path when validating a child. A continuous Morse signal may decode into several sequences. Check which suffixes can reach the end so enumeration only explores viable splits.

**Try it.** For `{"items":[{"a/b":"2[2[.]-]"},{"a/b":"-."},{"a/b":true},{}]}`, require a string field `a/b` in every item. Validate each item, extend the bracket decoder to accept `.` and `-` as literals, and segment the valid results with vocabulary `{a, et, e}`.

<details>
<summary>Check your result</summary>

The first field expands to `..-..-`. Each `..-` can be split as `e a` or `e et`, giving four combinations. `-.` has no decoding. The remaining items produce a type error at `/items/2/a~1b` and a missing-field error at `/items/3/a~1b`.

</details>

## Constrained Search and Partitioning

**Advanced options** · [Find All Bad Pairs with runTest](../google/12-find-all-bad-pairs.md) → [Dynamic Programming for GPU Document Batching](../amazon/11-bucket-batching-dp.md)

Start with an exhaustive solution you can use to check your work. For the bad-pair problem, reason about which candidate edges an oracle response rules out. For batching, reuse solutions to prefix subproblems and record where the final group starts.

**Try it.** Build an oracle on four items whose only bad pairs are `(A,B)` and `(A,C)` and verify that your search finds both. Then split `[1,2,2,6]` into two batches by trying all three cut points and check the boundary reconstructed by the DP.

<details>
<summary>Check your result</summary>

Both bad edges must appear. Keep `A` in the search after you find `(A,B)`. The three cuts give padded totals of `19, 16, 12` in order. The optimal groups are `[1,2,2]` and `[6]`, with `12 − 11 = 1` unit of padding.

</details>
