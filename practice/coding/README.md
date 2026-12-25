# Eight Python interview exercises

[简体中文](README.zh-CN.md) · [Atlas study guide](../../interview/en/study/README.md) · [Starter functions](starter.py)

Can your streaming counter handle two visits in the same second? Can you tell which cached keys a query can see? These are original practice problems built around ideas in the Atlas. Each one changes a constraint and asks you to explain what breaks. You can work on them in any order.

## Your first run

Use Python 3.10 or newer from the repository root. All exercises run locally with the standard library. No notebook, package installs, accounts or network access are required.

```sh
python3 practice/coding/check.py --list
python3 practice/coding/check.py window
python3 practice/coding/check.py window --hint
```

1. Pick a task below. Spend five minutes predicting the example and one edge case.
2. Open [starter.py](starter.py) and replace that function's `raise NotImplementedError`. Keep the signature. Aim for 15–25 minutes of coding.
3. Run the single-task command again. The initial `TODO` is intentional. On a failed check you see the first failing call, its expected and observed results, and a clue. Save your own smallest failing example.
4. Explain the invariant and complexity aloud. Try the follow-up before comparing your approach with [reference.py](reference.py). Revisit the task the next day from memory.

```sh
python3 practice/coding/check.py
python3 practice/coding/check.py window --reference
python3 practice/coding/check.py --reference
python3 practice/coding/check.py attention --lang zh
```

Omit the task name to check all eight. The reference run checks 71 public cases independently of your starter file. Exit codes are 0 for success, 1 for incomplete or failing tasks and 2 for command or import errors. The checker imports local Python functions, so only run code you trust. It accepts fixed task names and flags.

**Shared rules.** Leave inputs unchanged. Return the specified list or tuple, including its nested structure. Raise `ValueError` for the stated invalid inputs. Otherwise assume the types in [starter.py](starter.py) and finite numbers. Integer results are exact. For real-valued fields, the checker accepts integers or floats with absolute tolerance `1e-8` or relative tolerance `1e-15`. The complexity goals are for discussion. The [checks](cases.py) measure behavior.

| Choose a route | Start with | Then try |
| --- | --- | --- |
| Streaming and feature serving | `window` | `asof`, `waves` |
| Evaluation and search | `moments` | `threshold`, `fusion` |
| Inference and capacity | `attention` | `batches` |

## 1. `window` · Distinct visitors

A dashboard refreshes after each `(time, user)` event. Return the number of distinct visitors seen in `(time - span, time]` **so far**, one count per input row. Times are integers. Process equal timestamps in input order. Reject a decreasing timestamp or a nonpositive span. Aim for linear time.

```python
window([(0, "a"), (2, "b"), (3, "a"), (5, "a"), (5, "c")], 3)
# [1, 2, 2, 1, 2]
```

At time 5 the visit at time 2 expires. The first event at 5 sees only `a`. The next sees both `a` and `c`. **Follow-up.** Which state would you need if events arrived up to two seconds late?

[Recent clicks](../../interview/en/amazon/06-recent-ad-click-counter.md) · [Range duplicates](../../interview/en/google/13-range-duplicate-check.md)

## 2. `waves` · Parallel refresh rounds

Every refresh job takes one round. In an edge `(before, after)`, `before` must finish in a previous round. Return the earliest possible rounds, running **every** ready job each round. Sort names within each round. Include isolated jobs and ignore repeated edges. Reject duplicate job names, unknown endpoints and cycles, including self-dependencies. Aim for `O(E + V log V)` time.

```python
waves(["serve", "vocab", "docs", "index"],
      [("docs", "index"), ("vocab", "index"), ("index", "serve")])
# [["docs", "vocab"], ["index"], ["serve"]]
```

**Follow-up.** If workers have different job durations, how would you compute the earliest possible completion time with unlimited workers?

[Service dependencies](../../interview/en/apple/01-kubernetes-service-dependencies.md) · [Topological order](../../interview/en/amazon/01-service-shutdown-topological-sort.md)

## 3. `moments` · Merge shard statistics

Each worker sends `(count, mean, population_variance)`. Return the same triple for the combined data, counting each original observation equally. Population variance divides by the number of observations. Reject a negative count or variance, including on an empty shard. Otherwise ignore zero-count shards. If the total is zero, return `(0, 0.0, 0.0)`. Use one pass and constant extra space.

```python
moments([(2, 1, 1), (1, 4, 0)])
# (3, 2.0, 2.6666666666666665)
```

The first shard could be `[0, 2]`, the second `[4]`. Their combined squared deviations from 2 sum to 8. **Follow-up.** Add a trillion to every observation. Which quantities must stay unchanged?

[Variance](../../interview/en/amazon/07-numpy-mean-and-variance-mle.md) · [Distributed data](../../interview/en/amazon/17-distributed-training-data-pipeline.md)

## 4. `threshold` · Choose an alert threshold

Each `(score, label)` has an integer score and a binary label. An alert fires when `score >= cutoff`. Label 1 makes it a true positive (TP), label 0 a false positive (FP). Among observed score cutoffs, maximize TP subject to `FP <= max_fp`. Prefer fewer FP on ties. Return `(cutoff, TP, FP)` or `(None, 0, 0)` when no feasible cutoff catches a positive. Reject a negative budget or any label outside `{0, 1}`. Aim for one sort and a scan.

```python
threshold([(6, 1), (8, 0), (9, 1), (6, 0)], 1)
# (9, 1, 0)
```

Lowering to 8 only adds a false alarm. At 6, both tied samples enter and the budget is exceeded. **Follow-up.** If the team can review only 100 alerts per day, how does the constraint change?

[Classification metrics](../../interview/en/tiktok/12-mle-oral-fundamentals.md) · [Experiment design](../../interview/en/amazon/16-search-ranking-experimentation.md)

## 5. `attention` · Attention with cached keys

You receive `Q` rows of `K` pre-scaled logits, one scalar value per key and a length-`K` Boolean key mask. The queries correspond to the **last Q positions**. Row `i` can see key `j` only if `keep[j]` is true and `j <= K - Q + i`. Use zero-based indices. Return one softmax-weighted value per query, or 0 for a fully blocked row. Support large positive and negative scores. Reject `Q > K`, uneven row widths or any disagreement about `K`. Aim for `O(QK)` time.

```python
attention([[0, 0, 0, 99], [0, 0, 0, 0]], [1, 4, 8, 12], [False, True, True, True])
# [6.0, 8.0]
```

Row 0 averages 4 and 8. The logit 99 belongs to a future key. **Follow-up.** Change the final value to 120. Which output must stay fixed?

[Masks](../../interview/en/apple/07-transformer-attention-masks.md) · [KV caching](../../interview/en/amazon/04-multi-head-attention-kv-cache.md)

## 6. `fusion` · Merge ranked candidates

Combine lists of string IDs from several retrievers. Each source contributes `1/r` to an ID at its first **one-based** rank `r`. Repeated entries occupy positions but contribute no additional score in that source. Sum across sources. Return up to `k` unique IDs in descending score order, breaking exact ties by ascending Python string order. Reject negative `k`. Small pools allow exact rational arithmetic.

```python
fusion([["yak", "yak", "bee"], ["bee", "fox"]], 2)
# ["bee", "yak"]
```

The scores are `4/3` for bee, `1` for yak and `1/2` for fox. **Follow-up.** Can truncating each source to its top two before merging alter the winner?

[Search retrieval](../../interview/en/apple/12-app-store-search.md) · [Candidate budgets](../../interview/en/tiktok/09-dynamic-k-retrieval.md)

## 7. `asof` · Point-in-time features

An update is `(key, available_at, value)`. A request is `(key, now)`. Either list can arrive out of order. For each request, find the last update available at or before `now`. For identical keys and times, the last input write wins. Return `None` for missing, deleted (`value is None`) or expired records (`now - available_at >= ttl`). A deletion hides older values. Keep request order. Reject nonpositive `ttl`. Aim for logarithmic lookups after indexing.

```python
asof([("x", 5, 2), ("x", 0, 7), ("x", 5, 0)],
     [("x", 6), ("x", 9), ("x", 3), ("z", 4)], 4)
# [0, None, 7, None]
```

Zero is a valid feature. **Follow-up.** What goes wrong if offline joins use the event's occurrence time but it took an hour to publish the feature?

[Snapshots](../../interview/en/apple/13-snapshot-map.md) · [Forecasting](../../interview/en/apple/18-data-center-storage-forecasting.md)

## 8. `batches` · Plan padded work

Partition a queue of positive integer lengths into nonempty contiguous batches **without reordering**. A batch of `m` rows uses `m * max_length` padded units, at most `capacity`. Its cost is those units plus `launch_cost`. Minimize total cost, then the number of batches, then the list of exclusive end indices in lexicographic order. Return `(cost, ends)` or `(0, [])` for an empty queue. Reject nonpositive capacity, negative launch cost, nonpositive lengths and any row that cannot fit by itself. Aim for quadratic time and linear extra space.

```python
batches([4, 1, 1, 4], 8, 2)
# (16, [1, 3, 4])
```

The groups `[4]`, `[1, 1]`, `[4]` cost 6 + 4 + 6. Greedily filling two batches costs 20. **Follow-up.** If sorting the queue is allowed, what information must you keep to restore the original response order?

[Padded batches](../../interview/en/amazon/11-bucket-batching-dp.md) · [Moving data to compute](../../interview/en/apple/09-media-transfer-to-ml-compute.md)

## Check the lab itself

Run `python3 practice/coding/test_check.py` to test the checker and worked solutions without loading your starter file. The tests include direct scans of short event streams, enumeration of small threshold and batching problems, and a comparison of chunked attention with a full pass.
