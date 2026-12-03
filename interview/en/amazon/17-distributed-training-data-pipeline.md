# Amazon Interview Prep · 17 Distributed Training Data Pipeline

[Related practice and self-checks](../study/04-ml-systems.md#3-process-batches-budget-throughput-and-recover-after-failure)

**System design exercise · MLE / RE / Infra Eng · Hard.** A FAR interview report dated 2026-03-21 mentions a distributed training data pipeline. The exercise is to turn 1 PB of raw corpus data into reproducible, verifiable training shards within 72 hours. In decimal units, a single pass over the raw input requires sustained reads of about 3.86 GB/s, before accounting for decompression, intermediate reads and writes, and cross-node shuffles. Clarify how raw size is measured, the rerun deadline, the deduplication scope, and how quickly training consumes data.

```mermaid
flowchart LR
    A["S3 input snapshot"] --> B["Extraction and normalization"]
    B --> C["Tokenization"]
    C --> D["Exact deduplication"]
    D --> E["Near-duplicate candidates and verification"]
    E --> F["Quality filtering"]
    F --> G["S3 training shards and manifest"]
    H["Kafka or Kinesis increments"] --> A
```

**Use the same snapshot boundary for batch and streaming.** Pin object versions in the batch input manifest. For incremental data, first write immutable raw objects, then record the offset ranges for each Kafka partition or the Kinesis consumer positions to form a bounded snapshot. Late data goes into the next version. When Kafka is already used downstream, reuse partition-based consumption and replay. In AWS, managed Kinesis can reduce the operational work of running a messaging system. Compare retention, throughput per partition or shard, backlog, and replay deadlines. Send only lightweight metadata or object references through the messaging layer and keep the corpus itself in S3. [Apache Kafka · Design](https://kafka.apache.org/documentation/#design) · [AWS · Kinesis Data Streams](https://docs.aws.amazon.com/streams/latest/dev/introduction.html)

## Deep Dive · Balancing Deduplication Recall and Cost

- **Exact deduplication.** Pin the versions of text extraction, normalization, and tokenization. Compute SHA-256 over the normalized content and group by the full digest. If byte-for-byte confirmation is required, compare the normalized text of candidates with the same digest. A Bloom filter can screen candidates, with each hit verified against the actual key.
- **MinHash.** Convert each document into a set of 5-grams under fixed tokenization rules. The Jaccard similarity of two sets is `s = |A ∩ B| / |A ∪ B|`. In one random permutation, the probability that the smallest-ranked element of the union is also in the intersection equals `s`. This is exactly the event where the two sets have the same minimum. With `k` ideally independent permutations, the fraction of matching minima estimates `s` with variance `s(1−s)/k`. For documents too short to contain a 5-gram, use exact deduplication or an agreed rule for short texts. [Broder · Resemblance and Containment](https://cadmo.ethz.ch/education/lectures/FS18/SDBS/papers/broder.pdf)
- **LSH candidates.** Split the `k=b*r` signature values into `b` bands of `r` rows each. The probability that all rows in one band match is `s^r`. A collision in any band produces a candidate, so the candidate probability is `1 − (1 − s^r)^b`. Deduplicate candidates using canonically ordered document ID pairs, then keep pairs with an actual shingle Jaccard similarity `≥ 0.8`. With `r=12` and a recall target of at least 94% at `s=0.8`, solve for `b ≥ ceil(log(1−0.94)/log(1−0.8^12)) = 40`. This recall is the candidate rate under ideal hashing assumptions. Before deployment, estimate misses using a stratified labeled set and a sample of non-candidate pairs. [FineWeb · Deduplication Parameters](https://arxiv.org/html/2406.17557v1#A4.SS1)

| Bands b | Rows per band r | Signature length k | s=0.7 | s=0.8 | s=0.9 |
| --- | --- | --- | --- | --- | --- |
| 12 | 13 | 156 | 11.0% | 49.3% | 97.0% |
| 40 | 12 | 480 | 42.7% | 94.2% | Approx. 100% |

The 50% collision point for the first configuration is around 0.8, so about half the document pairs whose actual similarity just meets the threshold never become candidates. The second configuration requires more signature computation, shuffling, and verification. Choose parameters using both candidate pairs per million documents and recall on labeled data. Comparing every pair in a hot bucket with one million documents yields about `5×10¹¹` pairs. Remove repeated template fragments during extraction, apply exact deduplication, then handle very large buckets separately. If you apply a second bucketing pass or cap candidates, record the policy and measure the recall loss again.

**Quality and representative documents.** Filter with cheap signals such as language, length, and repetition ratio, then run a classifier on the remaining documents. Sample the retention rate by language and source. Near-duplicate verification produces document pairs. Before merging, decide whether matches can link transitively through an intermediate document. Select a representative using fixed quality rules, source priority, and document ID as the tiebreaker so worker arrival order cannot determine the result. [FineWeb · Deduplication and Filtering Ablations](https://arxiv.org/html/2406.17557v1)

## Reproducible Reruns and Training Throughput

1. **Keep logical shards fixed.** Map content digests to a fixed number of logical buckets. Sort records within each bucket by a stable key and split files using a deterministic size target. The number of workers can change while the logical assignment and file boundaries remain reproducible. Pin parsers, tokenizers, filtering models, the inference environment, random seeds, and write settings in the published manifest. Use deterministic operations and remove metadata that changes between runs, such as write timestamps.
2. **Allow retries and commit idempotently.** Derive each task key from the input snapshot, stage configuration, and logical partition. Name immutable shards by content digest and verify record count, token count, byte count, and SHA-256, then use a conditional write to commit the complete manifest. Training reads only successfully committed manifests. Run the same snapshot with different worker counts and inject a failure partway through. Compare the manifest and shard SHA-256 digests. [S3 · Conditional Writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html)
3. **Let training pull independently.** For example, use streamable MDS or WebDataset shards. Use the manifest to prefetch and cache shards, shuffle each epoch with a fixed seed, and checkpoint the sampler configuration and position. If training consumes 20 million tokens/s and new corpus data is steadily ready at only 15 million tokens/s, materialize enough data first. Look at ready tokens, read queue depth, and data loader wait time to find the bottleneck. If data is available and GPUs still wait on collectives, examine FSDP communication. Both FSDP1 strategies use reduce-scatter to aggregate and shard gradients. `FULL_SHARD` reshards after the forward pass and all-gathers parameters again before the backward pass. `SHARD_GRAD_OP` keeps unsharded parameters from the forward pass through the backward pass, saving a parameter all-gather at the cost of more GPU memory for parameters. [PyTorch · FSDP](https://docs.pytorch.org/docs/stable/fsdp.html)

**What should you measure when troubleshooting?** At each stage, record input and output record counts and byte counts, throughput, backlog, and worker p50 and p99 latency. Break down rejection reasons by source. For deduplication, track bucket sizes and the long tail of verification costs. If a small number of corrupt inputs repeatedly ties up tokenization workers, distinguish retryable storage errors from deterministic parsing failures. For parsing failures, record the cause, quarantine the objects, and continue processing the rest of the same snapshot. On the training side, track data wait time, GPU utilization, cross-node communication time, and actual token consumption per second.

**Capacity follow-up.** If usable data keeps arriving at 15M tokens/s and training consumes 20M tokens/s, 10 minutes of continuous training requires at least `(20−15)M × 600 = 3B` committed tokens in reserve, plus headroom for throughput fluctuations. If training keeps running, prefetching only delays depletion. To cover the gap, increase production, reduce consumption, or materialize the data before training.

See the previous question, [16 · Search Ranking and Online Experimentation](16-search-ranking-experimentation.md).
