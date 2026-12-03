# TikTok Interview Prep · 09 Dynamic K from Retrieval to Ranking

[Related practice and self-checks](../study/04-ml-systems.md#2-retrieve-rank-and-measure-user-benefit)

**MLE / RS · Hard.** The source notes list one report, dated January 28, 2026, from an onsite system design or research round.

## Define the reference results

The decision is **how many candidates to send to the detailed ranker for each request**. Pick a fixed, large candidate budget `K_ref`, such as 1,000. Run ranking and reranking on the same requests, features, and model versions to get a reference Top-N. For any candidate prefix `C_K`, first measure `|C_K ∩ TopN_ref| / |TopN_ref|`. This gives the fraction of reference results still available to the ranker. The fraction of candidates sent to the ranker that make the final selection can describe efficiency, and its denominator changes with K. Candidates can influence one another during ranking and diversity reranking, so also rerun the pipeline at smaller K values and compare final results and online user metrics. The large-K run provides a reproducible reference. [Two-stage architecture for candidate generation and ranking](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/)

Policy restrictions or a shortage of candidates can leave the reference Top-N with fewer than N items. Use the reference count actually returned for each request as the denominator. Report the empty-result rate separately and compare coverage on requests that have reference results.

## Three ways to choose K

| Method | Where the signal comes from | When to use it |
| --- | --- | --- |
| Predict a budget tier directly | Find the shortest prefix that meets the coverage target in logs collected with a large retrieval budget, then map the prefix length to one of several K tiers. Evaluate ranking cost and coverage together | When you need a simple set of controls with only a few preset budget tiers. Regenerate labels when the reference model version changes |
| Predict the probability that each candidate survives ranking | Train a lightweight model on the reference results from broad retrieval to estimate each item's probability `pᵢ` of appearing in the reference Top-N. If candidate order can change, select by probability and cap the result. If you need to preserve the retrieval prefix, sum probabilities outside it | When you need to explain a per-request increase in K and tune the budget policy using the same probabilities |
| Learn retrieval and budget routing jointly | Train with an objective that accounts for detailed ranking cost and preserving relevant candidates | When you can update retrieval and ranking together and have the ability to run full shadow replays and roll back |

**Training and calibration.** Use only features available before detailed ranking, such as session intent, retrieval source, candidate duplication, score gaps, and diversity. Production queue pressure can constrain the budget. Historical logs have no detailed ranking results for items outside the original K, so obtain labels from shadow runs with broad retrieval or a controlled sample with large K. Split training and calibration data by time. Check calibration with reliability plots, the Brier score, and the observed number of missed items. Compare Platt scaling, isotonic calibration, and temperature scaling, with separate checks for head and long-tail cases and for different retrieval sources. [Guo et al. on probability calibration](https://proceedings.mlr.press/v70/guo17a.html)

## An interpretable rule for limiting expected Top-N misses

If the probabilities of candidates outside the prefix appearing in the reference Top-N are `pᵢ`, the expected number of misses is their sum, by linearity of expectation. For example, suppose five candidates have probabilities `[0.8,0.6,0.35,0.15,0.1]`. Taking the first three leaves 0.25 expected misses, and taking the first four leaves 0.1. With an expected miss budget of 0.2, choose four. This budget controls the **average number of misses**. Track the rate of severe misses separately in production.

```python
from math import isclose, isfinite


def choose_prefix(probabilities, min_k, max_k, miss_budget):
    """Take finite probabilities in retrieval order and return (K, whether the expected misses meet the budget)."""
    if not 0 <= min_k <= max_k or not isfinite(miss_budget) or miss_budget < 0:
        raise ValueError("invalid K bounds or miss budget")
    if any(not 0 <= p <= 1 for p in probabilities):
        raise ValueError("each probability must be in [0, 1]")

    def meets_budget(missed):
        return missed <= miss_budget or isclose(missed, miss_budget, rel_tol=1e-12)

    size = len(probabilities)
    floor, k = min(min_k, size), min(max_k, size)
    omitted = sum(probabilities[i] for i in range(k, size))
    if not meets_budget(omitted):
        return k, False

    while k > floor and meets_budget(omitted + probabilities[k - 1]):
        omitted += probabilities[k - 1]
        k -= 1
    return k, True


p = [0.8, 0.6, 0.35, 0.15, 0.1]
assert choose_prefix(p, min_k=2, max_k=5, miss_budget=0.2) == (4, True)
assert choose_prefix(p, min_k=2, max_k=3, miss_budget=0.2) == (3, False)
assert choose_prefix([], min_k=2, max_k=5, miss_budget=0.2) == (0, True)
assert choose_prefix([0.8, 0.1, 0.2], min_k=1, max_k=1, miss_budget=0.3) == (1, True)
assert choose_prefix([0.0, 0.0], min_k=1, max_k=2, miss_budget=0) == (1, True)
```

**Rollout.** Serve live traffic with fixed K while shadow replays measure reference coverage, final Top-N performance, and ranking time under different budgets. Then split traffic by user and compare CTR, meaningful engagement, p95 and p99 latency, candidates sent to the ranker per request, and GPU usage. Slice by intent and long-tail cases. Set `K_min` and `K_max`, and log the selected K, expected misses, whether K hit the cap, and measured latency. Fall back to a validated fixed budget if calibration or the upstream model version is out of spec. If you need to retrieve a large candidate set before estimating probabilities, this version saves compute during detailed ranking. To reduce retrieval cost as well, predict a budget tier before retrieval or let retrieval expand the candidate set in batches.

Previous problem [08 · Agent Tool Use System Design](08-agent-tool-use-system-design.md).
