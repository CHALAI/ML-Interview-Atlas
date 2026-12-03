# Apple Interview Prep · 09 Large-Scale Media Migration and GPU Data Pipelines

[Related practice and self-checks](../study/04-ml-systems.md#3-process-batches-budget-throughput-and-recover-after-failure)

**MLE / Infra Eng / SWE · Hard · tech screen**. The source records one report, dated 2026-08-08.

Move 200 TB of images and videos from an on-premises data center to a cloud GPU cluster. First ask whether this is a one-time migration or an ongoing incremental transfer, what read rate the source disks can sustain, what bandwidth is available on dedicated and shared links, how file sizes are distributed, and whether the deadline includes verification and handoff. Assume **verification must finish within 72 hours**. Reserve 12 hours for setup, wrap-up, and recovery from failures, leaving 60 hours for the bulk transfer.

## Calculate bandwidth before choosing a transfer path

In decimal units, 200 TB = 200 × 10¹² bytes = 1.6 × 10¹⁵ bits. Transfer time is the total number of bits divided by the **measured throughput**. Estimate at 70% of line rate for now. Actual throughput depends on the slowest stage among source disk reads, network transfer, and object storage writes.

| Nominal link rate | Ideal transfer time | Transfer time at 70% throughput |
| --- | ---: | ---: |
| 1 Gbps | 18.52 days | 26.46 days |
| 10 Gbps | 44.44 hours | 63.49 hours |
| 100 Gbps | 4.44 hours | 6.35 hours |

A 60-hour window requires about **7.41 Gbps of sustained effective throughput**, corresponding to about **10.58 Gbps of nominal link capacity** at 70% utilization. A 10 Gbps link delivers an estimated 7 Gbps, so the copy alone would exceed the transfer window. In the interview, start with a trial using a mix of large and small files. Then select a path based on the full timeline, including shipping, import, and verification.

**Calculate object throughput too.** If all 200 TB consists of images around 256 KiB each, that comes to about 763 million objects. Individual uploads within 60 hours would require an average of about 3,530 objects per second, plus retries. Packing the objects into shards of around 512 MiB brings the average to about 1.72 shard completions per second. The byte volume stays approximately the same. Use this calculation to decide whether to add network capacity or reduce request volume first.

| Transfer path | How it works | What to compare |
| --- | --- | --- |
| Dedicated link or network | Run transfer workers with bounded concurrency in the source data center. Use multipart uploads for large videos to object storage in the same region. If requests for small images or directory scans become a bottleneck, bundle files into indexed, moderately sized shards. | Sustained disk throughput, network and request costs, use of production network capacity, and speed of retrying failed parts. |
| Encrypted transfer appliance | Size one or more appliances by usable capacity, copy the data to them, then ship them and import into the same landing zone. | Total time to receive the appliances, copy the data locally, ship, and import, as well as rental, logistics, labor, and chain-of-custody records. |

The initial bulk transfer can go by appliance while the network catches up on changes after the cutoff snapshot. Managed implementations are available for both multipart uploads and offline appliances. [Amazon S3 multipart upload](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) · [Google Cloud Transfer Appliance](https://docs.cloud.google.com/transfer-appliance/docs/4.0/overview)

## Verify the data in the landing zone

- **Freeze the source snapshot and manifest first.** Record each object's source path, version, length, expected destination key, and content checksum. If bundling small files, keep an index within each shard. Retry transfer of the affected object or segment after a failure. Verify how part checksums and whole-object checksums are computed. A multipart ETag cannot serve directly as the file content's MD5.
- **Land everything in object storage, then publish the dataset.** Use TLS and private links for transport, with encryption at rest and least-privilege access. Save upload IDs, completed parts, and checksum results. Use the same logical object version for retries and upload only missing or corrupted parts. Verify object counts, byte counts, and content checksums before publishing the versioned manifest for consumers. Use training nodes' local disks as disposable caches. [Amazon S3 multipart uploads and integrity checks](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html)
- **Handle ongoing incremental transfers.** Send events for completed objects to a queue so workers can scale independently. On the consumer side, use the object key, version, and processing configuration as the idempotency key. Acknowledge messages after processing completes. Move messages to a dead-letter queue once they exceed the retry threshold. Reconcile periodically to find events that were never sent or objects that were missed.

## Feed the GPUs

Deduplicate offline, test decoding, and transcode as needed. Split training and validation data by user or source video before writing examples into training shards that can be read in parallel. With distributed loading, shuffle the shards each epoch, assign them by rank and worker, and shuffle within each shard with a bounded buffer. Decode in parallel on CPUs and prefetch the next batch. Cache frequently accessed data on local SSDs and overlap data loading with GPU computation. Choose shard sizes from measurements, taking into account both sample counts and video decode times so GPUs do not wait on slower workers.

**Estimate the input rate.** With 64 GPUs processing 180 images each per second and an average compressed image size of 256 KiB, input throughput is about **3.02 GB/s**, before accounting for rereads and cache misses. When GPUs wait for data, measure object storage read throughput and request latency, then CPU decode queue depth and decode times, then how long the GPU spends waiting for data per step. Run once with a cache of decoded data and once with synthetic batches to isolate storage reads, decoding, and model computation.

See the previous problem, [08 · Vectorized K-Means](08-vectorized-kmeans.md).
