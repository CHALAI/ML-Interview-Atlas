# Amazon 面试备考 · 17 分布式训练数据管线

**MLE / RE / Infra Eng · Hard · 现场系统设计**。材料为 2026-03-21 的一则 FAR 面试记录。练习目标是在 72 小时内处理 1 PB 原始语料。按十进制单位，仅读一遍原始输入就要持续约 3.86 GB/s，另计解压、中间数据读写和跨节点 shuffle。先问清原始体积的口径、重跑时限、去重范围和训练端消耗速度。

```mermaid
flowchart LR
    A["S3 输入快照"] --> B["提取与规范化"]
    B --> C["分词"]
    C --> D["精确去重"]
    D --> E["近重复候选与复核"]
    E --> F["质量筛选"]
    F --> G["S3 训练分片与清单"]
    H["Kafka 或 Kinesis 增量"] --> A
```

**批与流共用同一边界。** 批处理用输入清单固定对象版本。增量先落不可变原始对象，再记录 Kafka 各分区的 offset 范围或 Kinesis 消费位置，形成有界快照，迟到数据进下一版。已有 Kafka 下游时沿用分区消费与回放，AWS 内部且希望减少运行消息系统的工作时可选托管 Kinesis。比较保留期、分区或分片吞吐、积压及回放时限。消息层只传轻量元数据或对象引用，语料本体放 S3。 [Apache Kafka · Design](https://kafka.apache.org/documentation/#design) · [AWS · Kinesis Data Streams](https://docs.aws.amazon.com/streams/latest/dev/introduction.html)

## 深挖 · 去重如何兼顾召回和成本？

- **精确去重。** 文本抽取、规范化和分词都固定版本。对规范化后的内容算 SHA-256，按完整摘要分组。若要求逐字节确认，同摘要的候选再比较规范化文本。Bloom filter 可预筛，命中仍需按真实键核实。
- **MinHash。** 把每篇文档转成固定分词规则下的 5-gram 集合。两集合的 Jaccard 相似度为 `s = |A ∩ B| / |A ∪ B|`。一次随机排列中，并集排名最小的元素落在交集的概率为 `s`，正好对应两者最小值相同。理想独立的 `k` 次排列用匹配比例估计 `s`，方差为 `s(1−s)/k`。短到没有 5-gram 的文档走精确去重或已约定的短文本规则。 [Broder · Resemblance and Containment](https://cadmo.ethz.ch/education/lectures/FS18/SDBS/papers/broder.pdf)
- **LSH 候选。** 把 `k=b*r` 个签名值分为 `b` 个 band，每个有 `r` 行。一组全相同的概率为 `s^r`，任一组碰撞就产生候选，所以候选概率为 `1 − (1 − s^r)^b`。候选统一按有序文档 ID 对去重，再按真实 shingle Jaccard `≥ 0.8` 复核。固定 `r=12`，要求在 `s=0.8` 时召回至少 94%，解得 `b ≥ ceil(log(1−0.94)/log(1−0.8^12)) = 40`。这里的召回是理想哈希假设下的候选率，部署前要在分层标注集和非候选样本上估漏检。 [FineWeb · Deduplication Parameters](https://arxiv.org/html/2406.17557v1#A4.SS1)

| band 数 b | 每组行数 r | 签名长度 k | s=0.7 | s=0.8 | s=0.9 |
| --- | --- | --- | --- | --- | --- |
| 12 | 13 | 156 | 11.0% | 49.3% | 97.0% |
| 40 | 12 | 480 | 42.7% | 94.2% | 约 100% |

第一组曲线的 50% 碰撞点约为 0.8，但会漏掉约一半刚过门槛的候选。第二组要做更多签名计算、shuffle 和复核。用每百万文档的候选对数和标注集召回共同选参数。一个含 100 万文档的热桶直接两两比对会产生约 `5×10¹¹` 对。抽取时先清理重复的模板片段，做完精确去重后对超大桶单独处理。若二次分桶或截断候选，记录该策略并重新量化召回损失。

**质量与代表文档。** 用语言、长度、重复比例等便宜信号筛选，再让分类器处理幸存样本。抽样检查不同语言和来源的保留率。近重复复核产出文档对，合并时先约定是否允许通过中间文档传递。选代表时用固定的质量规则、来源优先级和文档 ID 决胜，避免按 worker 到达顺序取第一篇。 [FineWeb · 去重与筛选消融](https://arxiv.org/html/2406.17557v1)

## 重跑一致与训练端吞吐

1. **逻辑分片固定。** 用内容摘要映射到固定数量的逻辑桶，桶内按稳定键排序，再按确定性的大小目标切文件。工作节点可增减，逻辑归属与文件边界保持可复算。发布清单固定解析器、tokenizer、过滤模型、推理环境、随机种子与写入设置。使用确定性算子，去掉写入时间等会随重跑变化的元数据。
2. **允许重试，提交幂等。** 按输入快照、阶段配置和逻辑分区生成任务键。先用内容摘要命名不可变分片并校验条数、token 数、字节数和 SHA-256，再用条件写入提交完整清单。训练端只读提交成功的清单。用不同 worker 数同跑一份快照，并注入一次中途失败，比较清单和分片的 SHA-256。 [S3 · Conditional Writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html)
3. **训练独立拉取。** 例如用可流式读取的 MDS 或 WebDataset 分片，根据 manifest 预取、缓存并用固定种子做 epoch shuffle，checkpoint 记录采样配置和位置。假设训练侧消耗 20 M token/s，而新语料稳定就绪的速度只有 15 M token/s，先物化足量语料，再用就绪 token、读取队列深度和 dataloader 等待时间找瓶颈。若数据一直可读、GPU 仍在等 collective，再看 FSDP 的通信。两种 FSDP1 策略都用 reduce-scatter 聚合并分片梯度。`FULL_SHARD` 在前向后重新分片，反向前需要再 all-gather 参数。`SHARD_GRAD_OP` 从前向保留解分片参数到反向，省下一次参数 all-gather，代价是更高的参数显存占用。 [PyTorch · FSDP](https://docs.pytorch.org/docs/stable/fsdp.html)

**排障看哪些数字？** 每阶段记输入输出记录数、字节数、吞吐、积压和 worker p50/p99，再按来源拆丢弃原因。去重看桶大小和复核成本的长尾。分词发现少量损坏输入反复占 worker 时，区分可重试的存储错误和确定性解析失败，给后者记错误原因、隔离对象并继续处理同一快照的其他数据。训练端同时看 data wait、GPU 利用率、跨节点通信时间和消费端实际 token/s。

上一题见 [16 · 搜索排序与线上实验](16-search-ranking-experimentation.md)。
