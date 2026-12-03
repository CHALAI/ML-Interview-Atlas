# Amazon Interview Prep · 23 Music Recommendation and CTR Modeling

[Related practice and self-checks](../study/04-ml-systems.md#2-retrieve-rank-and-measure-user-benefit)

**Modeling discussion · RS / MLE · Phone screen.** An interview account dated September 16, 2026, mentions music CTR modeling. The exercise is to predict the click probability of song cards on the home page, then test whether the change improves actual listening. First agree on what counts as an impression, how clicks are attributed, and how success is measured.

## From Impression Logs to Ranking

Each training example is a card that was actually visible, keyed by `impression_id`. For the exercise, label an example positive when a user clicks that card in the same session within 10 minutes of exposure. Count at most one positive per impression and exclude autoplay from click labels. Generate negatives after the attribution window closes and logging completeness has been checked. The model estimates `P(click | impression, user, song, context)`.

| Approach | Why choose it | Trade-offs to test |
| --- | --- | --- |
| Sparse logistic regression | Train with regularized binary cross-entropy on user interests, song ID, artist, time of day, and device. It is easy to investigate a feature or segment | The set of manually designed crosses determines which user–song interactions the model can learn |
| Embeddings plus a small MLP | Concatenate user, song, and context embeddings to learn nonlinear interactions. A linear branch can also use the sparse features. Sum both branches' logits and train jointly | Training and serving become more involved, and long-tail ID embeddings may be unreliable. Compare quality, calibration, and p95 latency on the same candidate set |

**Sparse features.** A linear model can store the index and value of each nonzero feature and avoid allocating a full one-hot vector for every example. Map rare IDs to an unknown bucket or back off to broader artist or genre features. When hashing features, measure the impact of bucket collisions. Embedding lookups read only the rows used by the example. Budget the entire table as `vocabulary size × dimension × bytes per element`, plus optimizer state during training. [Wide & Deep Learning](https://arxiv.org/abs/1606.07792)

**Song embeddings.** Use co-listening and playlist histories to train behavioral representations, and add content embeddings derived from audio and metadata. Generate audio embeddings before new songs go live and supplement them with artist, language, and genre. Historical popular tracks can help train an alignment between content and behavioral embeddings. Validate that alignment separately on held-out new songs. Controlled exploration gives new songs exposure and allows behavioral features to accumulate. [Deep Content-Based Music Recommendation](https://proceedings.neurips.cc/paper/2013/hash/b3ba8f1bee1238a2f37603d90b58898d-Abstract.html)

## Offline Scores and Production Impact

- **Check timestamps first.** Split training, validation, and test sets by impression time. Fit preprocessing and the rare-feature vocabulary on training data alone. Check two leakage paths. First, compute song popularity and user histories only from events ingested before the impression. Second, cut off behavioral data for the song encoder within the training period, and exclude interactions after release when testing new-song cold start.
- **Evaluate ranking and calibration separately.** Compare log loss, reliability diagrams, and AUC on impression logs. Measure NDCG@K on a fixed set of labeled candidates. Position affects clicks, so break down diagnostics by rank. When feasible, randomize a small fraction of positions to estimate propensities for correction. Gather evidence about unshown songs through exploration that gives those candidates exposure. [Joachims et al. · Unbiased Learning-to-Rank](https://arxiv.org/abs/1608.04468)
- **Keep assignment stable at the user level.** For this exercise, each arm's CTR is clicked impressions divided by all valid impressions. Estimate uncertainty at the user level. For example, bootstrap users within each arm and recompute the ratio of total clicked impressions to total impressions. Track qualified listens or listening minutes per enrolled user, along with early skips, catalog coverage, and serving p95 latency. [16 · Search Ranking and Online Experimentation](16-search-ranking-experimentation.md)

## When the Interviewer Says “CTR Improved by 2%”

From a 10% baseline, a **2% relative lift** gives 10.2%, an increase of 0.2 percentage points. A **2-percentage-point increase** gives 12%, a 20% relative lift. Ask for the raw click and impression counts, the experiment duration, and a confidence interval. Check for sample ratio mismatch, changes in impression logging or attribution, and differences in impressions per user. Then examine prespecified segments such as new versus returning users and popular versus long-tail songs, along with qualified listening and skip rates.

**Work through a denominator change.** Each arm has 100 enrolled users. Control has 1,000 impressions and 100 clicks. Treatment has 800 impressions and 88 clicks. CTR rises from 10% to 11%, while clicks per user fall from 1 to 0.88. Check instrumentation and impression rank, then use qualified listening per enrolled user to evaluate the product outcome.

**Decision and follow-up.** Compare the result with the prespecified minimum meaningful lift and guardrails. If CTR rises while listening quality falls, identify which positions or songs drove the change. If the primary metric and guardrails meet their criteria, ramp gradually, keep a way to restore the old ranker, and retain a suitable long-term holdout. After ramp-up, watch for novelty wearing off, long-tail coverage shifts, and calibration after retraining. Document which segment-level effects remain uncertain. [Kohavi et al. · Interpreting Experiment Metrics](https://www.microsoft.com/en-us/research/wp-content/uploads/2020/08/2017-08-KDDMetricInterpretationPitfalls.pdf)

Previous guide [22 · Machine Learning Breadth Oral Questions](22-ml-breadth-orals.md).
