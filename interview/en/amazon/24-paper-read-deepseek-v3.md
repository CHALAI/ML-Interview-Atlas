# Amazon Interview Prep · 24 FAR Paper Reading and Technical Discussion

[Related practice and self-checks](../study/05-interview-practice.md#2-build-a-research-defense-around-the-evidence)

**Research paper discussion preparation · RS / MLE.** A FAR interview account dated March 21, 2026, describes receiving a paper 48 hours in advance. The interview included about 30–35 minutes on the paper and 20–25 minutes on Leadership Principles. Use the DeepSeek-V3 technical report as the reading exercise below.

## Seven Questions for a One-Page Outline

| Question | What to put in the outline |
| --- | --- |
| Problem | Who faced the bottleneck, what it was, and which metric reveals it |
| Main idea | The mechanism and one expected benefit in a sentence |
| Architecture | Draw the data, tensor, and state flow. Circle what changed |
| Design trade-offs | Pick a plausible baseline, state the comparable budget, and explain what each approach costs |
| Evidence | Identify a key table and record the controls, training conditions, and metrics |
| Limitations | State which models, datasets, and hardware the evidence covers, and name the next experiment that could overturn the conclusion |
| Production deployment | Use request volume, length distributions, and latency targets to decide what to measure and where to add capacity |

## DeepSeek-V3 · Three Topics to Discuss in Depth

**State the measurement scope.** The report gives 671B total parameters, 37B activated per token, and 14.8T pretraining tokens. The reported 2.788M H800 GPU-hours cover the formal pretraining, context extension, and post-training runs. Research exploration and ablations are accounted for separately. Total parameters inform weight storage, while activated parameters inform per-token compute estimates. [DeepSeek-V3 §1 and Table 1](https://arxiv.org/html/2412.19437v2#S1)

1. **MLA · What gets compressed?** Each layer caches a joint KV latent `c^{KV}` and a separate RoPE key `k^R` per token. Absorb the up-projection of the content key into the query side using `qᵀWc = (Wᵀq)ᵀc`. The report uses dimensions 512 and 64 for the two components. With 61 layers and BF16, the cache for those two components is about 2.14 GiB for one 32,768-token request, before metadata and allocation headroom. To compare MLA and GQA, sweep concurrency with the same hardware, precision, and length distribution. Measure quality, cache usage, decode throughput, and p95 per-token latency. [DeepSeek-V3 §2.1.1 and §4.2](https://arxiv.org/html/2412.19437v2#S2.SS1.SSS1) · [21 · KV Cache Sizing](21-transformer-attention-deep-dive.md)
2. **MoE · Routing and load.** Add a bias to each expert's affinity score for top-k selection. The original affinity scores determine the mixture weights of the selected experts. Each step lowers the bias of overloaded experts and raises the bias of underloaded experts. The production model also retains a small sequence-level auxiliary loss. Table 5's 228.7B-parameter ablation uses the same architecture and training data across conditions. Pile-test improves from 0.656 to 0.652 BPB, and MMLU drops from 68.3 to 67.2. The small-scale results in §4.5.3 show that batch-level auxiliary loss can also achieve similar validation loss. A follow-up experiment could vary balancing granularity and the penalty mechanism separately, match overall load balance, and then measure expert congestion, validation loss, and p99 communication time by domain. [DeepSeek-V3 §2.1.2](https://arxiv.org/html/2412.19437v2#S2.SS1.SSS2) · [Table 5 and §4.5.3](https://arxiv.org/html/2412.19437v2#S4.SS5)
3. **MTP · Evaluate training and inference separately.** The main model predicts the next token. An extra module combines the main model representation and the next token's embedding to predict the token after that. Table 4 ablates MTP in a 228.7B-parameter inference model, with both training runs using the same number of tokens. After discarding the extra module, the MTP-trained model improves HumanEval Pass@1 from 44.5 to 53.7. A single-token prediction baseline with the same GPU-hours could help distinguish the effect of the training objective from added compute. If you keep MTP for speculative decoding, have the main model verify the proposals. The report measures a second-token acceptance rate of 85%–90% and roughly 1.8 times the decoding tokens per second. Retest acceptance, per-request latency, and host throughput on a mix of short and long requests. [DeepSeek-V3 §2.2](https://arxiv.org/html/2412.19437v2#S2.SS2) · [Table 4](https://arxiv.org/html/2412.19437v2#S4.SS5.SSS1) · [§5.4.3](https://arxiv.org/html/2412.19437v2#S5.SS4.SSS3)

**DualPipe follow-up.** Feed microbatches from both ends of the pipeline and overlap forward and backward computation with all-to-all expert routing. Table 2 also accounts for parameter replicas and peak activation memory. When porting the approach, measure effective training tokens per second, pipeline bubbles, and communication that remains on the critical path. Check whether your cluster's bandwidth and GPU memory support similar gains. [DeepSeek-V3 §3.2.1, Figures 4–5, and Table 2](https://arxiv.org/html/2412.19437v2#S3.SS2.SSS1)

## Turn Paper Numbers into a Capacity Estimate

Assume a peak of 10,000 requests/s, with an average of 2,000 input tokens and 256 output tokens per request. This requires about 20M input tokens/s and 2.56M output tokens/s. Load-test prefill and decode using actual request length distributions. Record time to first token (TTFT) and the mean interval between generated tokens within a request after the first token (TPOT). Compare p95 for each, throughput within the latency target, and cost per token. Near capacity, also test expert hotspots, KV queueing, and cross-host bandwidth. The report's H800 deployment example uses units of 32 GPUs for prefill and 320 GPUs for decode. Measure capacity for your own replica configuration. [DeepSeek-V3 §3.4](https://arxiv.org/html/2412.19437v2#S3.SS4)

**Capacity follow-up.** Suppose a prefill deployment unit can process 200,000 input tokens/s and a decode unit can generate 40,000 output tokens/s at the target latency. Throughput alone requires at least 100 prefill units and 64 decode units at peak, before fault-tolerance headroom. Then load-test KV transfer and queueing between the two stages, and verify latency for short and long requests separately.

**Rehearsal.** Fill out the seven-point outline and mark three figures or tables on your first read. Then draw the architecture from memory. Take five minutes to present the problem, mechanism, and result. Give a peer ten minutes to challenge one ablation and one deployment assumption. Prepare a STAR story with your own facts and metrics for the behavioral questions. [19 · Leadership Principles Behavioral Interviews](19-leadership-principles-behavioral.md)

Previous guide [23 · Music Recommendation and CTR Modeling](23-music-recommendation-ctr.md).
