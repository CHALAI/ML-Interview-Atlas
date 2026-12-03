# Google Interview Prep · 16 ML System Design

[Related practice and self-checks](../study/04-ml-systems.md#2-retrieve-rank-and-measure-user-benefit)

**MLE / RS · L4–L5.** The notes rate this topic as High frequency, with the latest account dated 2026-10-02. It appears in technical screens and onsite system design interviews. The traffic, budgets, and model choices below are assumptions for a mock interview.

## 60-minute whiteboard exercise · Design Watch-next recommendations

**Prompt.** Given a user, the video they just watched, and a catalog of eligible content, return 10 next-video candidates for the end screen. Walk through retrieval, reranking, and graceful degradation, then explain how you would use offline replay and online experiments to decide whether to launch the new version.

| Time | What to cover on the whiteboard |
| --- | --- |
| 0–8 min | Show 10 recommendations after the current video ends. Set the objective, peak traffic, p95 latency, and freshness requirements. Specify when to recommend based on the current session and when to consider long-term preferences. |
| 8–18 min | Log impressions and their positions, the current video, plays and qualified views, skips, and negative feedback. Define deduplication keys, label windows, and which features the model may use during training. |
| 18–33 min | Start with a baseline that combines popularity and co-occurrence. Design two-tower retrieval, lightweight ranking, full ranking, and reranking. Explain why each stage is needed and where you would sample negatives. |
| 33–45 min | Draw offline training, model deployment, nearline behavior updates, online features, and the index. Cover model and feature versioning, tail latency, and timeout fallbacks. |
| 45–55 min | Evaluate offline with a time-based split before running an A/B test. Specify the primary metric, guardrails, user segments, and rollback criteria. |
| 55–60 min | Estimate index size, pick a bottleneck and explain how to measure it, or answer a cold-start follow-up. |

### What retrieval and ranking learn

- **Retrieval.** Use a user tower to encode the current video, recent behavior, and long-term preferences, and an item tower to encode candidate videos. Precompute candidate embeddings offline. Use ANN search to retrieve candidates by dot-product score. Train with the next video the user actually watched long enough to qualify in the current context as the positive, and other candidates in the batch as negatives. The loss can be written as `-log(exp(s_pos / τ) / Σⱼ exp(s_j / τ))`, with both the positive and sampled negatives in the denominator. Another user's positive may also be a video this user would watch, so discuss false negatives and sampling bias.
- **Ranking.** Start with a logistic regression or GBDT baseline that uses the retrieval score and session and item features available before the impression. Define a binary label for whether the user watches enough of the video within the attribution window after an impression. Account for video duration when setting the threshold. Only served impressions whose observation windows have closed can receive a negative label. Unshown videos are unlabeled for this task. A later model can predict qualified views, skips, and negative feedback in parallel, followed by deduplication, diversity constraints, and frequency caps.
- **Metrics.** Use Recall@K to check how many positives retrieval retains and NDCG@K to evaluate ranking. Measure ANN recall against exact nearest neighbors, and separately measure how often the retrieval stage finds the video the user actually watches next. Randomize online experiments by user and track qualified views per user. Monitor negative feedback, retention, impression concentration, and latency. Counterfactual comparisons using log replay require exposure coverage and logged impression probabilities. Treat content omitted by the old ranker as unlabeled.

The public YouTube recommendations paper describes a two-stage architecture for candidate generation and ranking. The labels and budgets above are for whiteboard practice. [Covington et al. · Deep Neural Networks for YouTube Recommendations](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/)

### Write down a loss and one update

For logistic regression, let `z = w·x` and `p = sigmoid(z)`. The binary cross-entropy is `−y log(p) − (1−y) log(1−p)`. Its gradient with respect to `w` is `(p−y)x`, so an SGD step is `w ← w − η(p−y)x`. To include a bias, append a feature that is always 1.

```python
from math import exp


def logistic_sgd_step(weights, features, label, learning_rate):
    logit = sum(w * x for w, x in zip(weights, features, strict=True))
    tail = exp(-abs(logit))
    probability = 1 / (1 + tail) if logit >= 0 else tail / (1 + tail)
    error = probability - label
    return [w - learning_rate * error * x for w, x in zip(weights, features, strict=True)]


assert logistic_sgd_step([0.0, 0.0], [1.0, 2.0], 1, 0.1) == [0.05, 0.1]
assert logistic_sgd_step([1000.0], [1.0], 0, 0.1) == [999.9]
```

### Cold start, latency, and rollout

- **Three ways to handle cold start.** For new users, start with popular candidates by region and current context. This gives good coverage with limited personalization. Retrieve new videos using content embeddings from titles, images, and audio, and check quality across modalities. Allocate a small share of traffic to controlled exploration for new content to collect impressions and feedback, accepting short-term metric fluctuations. Increase the weight of collaborative signals once the user has accumulated enough history.
- **Estimate a budget.** Assume peak traffic of 10,000 QPS and an end-to-end p95 target of 120 ms. Allocate 25 ms for features, 30 ms for retrieval, 20 ms for lightweight ranking, 25 ms for full ranking, 10 ms for reranking, and 10 ms for network and queuing. Start with about 1,000 candidates, narrow them to 200 with lightweight ranking and to 50 with full ranking, then return 10. Use stage budgets to diagnose timeouts and measure end-to-end p95 on the full request path. Fifty million 128-dimensional FP16 embeddings take about 12.8 GB, with additional space for the ANN index, replicas, and metadata.
- **Keep training and serving aligned.** Backfill training features as of the impression timestamp and share feature definitions and versions between offline and online pipelines. Generate long-term features offline, update recent behavior nearline, and compute only request-specific features online. Compare training and serving features on the same requests, and monitor late and missing data, drift, and index coverage. If ANN search or a heavier model times out, fall back to cached candidates that passed the same policy filters or use the lightweight ranker. Start with a small share of traffic, then use data quality, p95 latency, and metric guardrails to decide whether to ramp up or roll back.

**Metrics follow-up.** Suppose click-through rate rises while qualified views fall. Define the primary metric as the number of qualified views in a fixed observation window divided by the number of randomized users, including those with zero views. Then examine clicks, immediate exits, and negative feedback by position and video duration. Explain which changes would lead you to revise the training objective, keep the control, or roll back.

## How to approach other variants

| Variant | Where to start and what to discuss |
| --- | --- |
| Real-time e-commerce or social recommendations | Separate long-term preference from the current session. Compare nearline refreshes with online computation, define the conversion window for the use case, and treat inventory, visibility, and repeat impressions as constraints. |
| Identify a species from a leaf photo | Encode the image, use ANN to retrieve reference images, then rerank candidate species. Ask for another photo when the species is unknown or confidence is low. Start with serving budgets of 50 ms for encoding and 20 ms for vector search, and evaluate recall and abstention by species. |
| RAG chat over mixed data | Route questions to read-only SQL or document retrieval based on their type, and preserve the evidence and citations from each source. Evaluate answer accuracy, evidence support, and abstention. When queries time out or evidence conflicts, return the verified portion. |
| Enterprise document search agent | Start with permission-filtered retrieval, reranking, and cited answers. Call tools only when the task requires multiple steps. With 100,000 users making 20 requests per day each, expect about 2 million requests per day, or 23 QPS on average. At 10 times average load, peak traffic is about 230 QPS. Break down an 800 ms time-to-first-token target by stage, and partition caches by access scope. |
| Short-video deduplication | Use exact hashes to find identical files first, retrieve near duplicates using visual fingerprints or segment embeddings, then verify segment alignment. For large indexes, measure candidate recall, load on popular buckets, and false positives. Evaluate on the same labeled set before and after vector compression. |
| NLP clustering and taxonomy expansion | Set annotation consistency rules, deduplicate, and sample by stratum. Use clusters to discover candidate categories, then update the taxonomy after human review. Set a threshold for assigning unknown categories online, and track traffic for new categories and misclassification over time. |
| Music and conversational recommendations | Define separate signals for plays, skips, and saves, and preserve the playback queue and repeat controls. Have an LLM extract constraints from natural language, then use the recommendation service to return playable, licensed tracks and log the evidence behind explanations. |
| Image classification, moderation, or risk controls | Define the costs of false negatives and false positives. Use thresholds to route cases to tiers such as low-risk approval and high-risk review. Track precision, recall, calibration, and drift by class and user group. Pair appeals with random reviews to account for selection bias in appeal samples. |

For practice, swap Watch-next for leaf identification or enterprise search. Recalculate traffic and latency, write out labels and a loss, and explain how you would diagnose a metric that regressed online. [Chip Huyen · Designing Machine Learning Systems](https://www.oreilly.com/library/view/designing-machine-learning/9781098107956/)

Previous exercise · [15 · Decode String](15-decode-string.md).
