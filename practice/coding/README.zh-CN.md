# 八道 Python 面试编程练习

[English](README.md) · [Atlas 学习路线](../../interview/study/README.md) · [答题文件](starter.py)

同一秒内收到两条访问记录，实时计数器该怎么更新？给模型追加一段新文本时，每个查询能看到哪些缓存的键？这里的八道原创练习取材于 Atlas 笔记。每道题都换了一条约束，做完后试着说清楚原来的解法哪里需要改。可以任选一题开始。

## 第一次练习

在仓库根目录运行以下命令。使用 Python 3.10 或更高版本，所有练习都在本地运行，只用标准库，无需安装其他包、启动笔记本、注册账号或联网。

```sh
python3 practice/coding/check.py --list --lang zh
python3 practice/coding/check.py window --lang zh
python3 practice/coding/check.py window --hint --lang zh
```

1. 选一道题，花五分钟手算示例和一个边界情况。
2. 打开 [starter.py](starter.py)，保留函数签名，把对应的 `raise NotImplementedError` 换成你的实现。给自己 15–25 分钟。
3. 再次运行单题检查。初始状态显示「待完成」是正常的。检查未通过时，工具会显示首个失败的函数调用、预期值、实际值和一条提示。记下你能找到的最小反例。
4. 口述算法保持的不变量和复杂度。先想想追问，再对照 [reference.py](reference.py) 中的参考实现。第二天合上资料重做一次。

```sh
python3 practice/coding/check.py --lang zh
python3 practice/coding/check.py window --reference --lang zh
python3 practice/coding/check.py --reference --lang zh
python3 practice/coding/check.py attention --lang en
```

省略题名会检查全部八题。参考实现可独立运行 71 个公开用例，无需先完成答题文件。退出码 0 表示成功，1 表示有题目尚未完成或未通过，2 表示命令或导入有误。检查器只接受固定题名和命令选项。它会导入本地 Python 函数，请只运行可信的代码。

**通用约定。** 不要修改输入。返回指定的列表或元组，嵌套结构也要一致。对题目列出的非法输入抛出 `ValueError`。其余输入可假设符合 [starter.py](starter.py) 标注的类型，数值均为有限数。整数结果要求精确相等。实数结果可以是整数或浮点数，绝对误差容限为 `1e-8`，相对误差容限为 `1e-15`，满足其一即可。[用例](cases.py) 检查函数行为，复杂度目标留给口述分析。

| 练习方向 | 先做 | 再做 |
| --- | --- | --- |
| 流式数据与在线特征 | `window` | `asof`、`waves` |
| 模型评估与搜索 | `moments` | `threshold`、`fusion` |
| 推理与容量规划 | `attention` | `batches` |

## 1. `window` · 活跃用户去重

仪表盘每收到一条 `(time, user)` 事件就刷新一次。在**已经收到的记录**里，统计时间范围 `(time - span, time]` 内的不同用户数，每条事件输出一个数。时间是整数，同一时刻的事件按输入顺序处理。如果时间倒退，或 `span` 非正，抛出异常。目标是线性时间。

```python
window([(0, "a"), (2, "b"), (3, "a"), (5, "a"), (5, "c")], 3)
# [1, 2, 2, 1, 2]
```

时刻 5 到来时，时刻 2 的访问刚好过期。收到第一个时刻 5 的事件后，窗口里只有 `a`，收到第二个后则有 `a` 和 `c`。**追问** 如果事件最多会迟到两秒，需要额外保留哪些状态？

[近期点击计数](../../interview/amazon/06-recent-ad-click-counter.md) · [区间重复查询](../../interview/google/13-range-duplicate-check.md)

## 2. `waves` · 并行刷新轮次

每个刷新任务占一轮。依赖边 `(before, after)` 表示运行 `after` 前，`before` 必须已在更早的轮次完成。让每个任务尽早启动，每轮运行**所有**已就绪的任务。按轮次返回任务名列表，每轮内部按名称升序排列。孤立任务也要运行，重复的边只算一次。任务名重复、边的端点不存在，或出现环（包括自依赖）时抛出异常。目标时间复杂度为 `O(E + V log V)`。

```python
waves(["serve", "vocab", "docs", "index"],
      [("docs", "index"), ("vocab", "index"), ("index", "serve")])
# [["docs", "vocab"], ["index"], ["serve"]]
```

**追问** 如果每个任务的耗时不同，但有足够多的执行单元，怎样求全部任务最早完成的时间？

[服务依赖](../../interview/apple/01-kubernetes-service-dependencies.md) · [拓扑顺序](../../interview/amazon/01-service-shutdown-topological-sort.md)

## 3. `moments` · 合并分片统计量

每个工作节点发来 `(样本量, 均值, 总体方差)`。求合并全部样本后的同一个三元组。每个原始样本的权重相同，总体方差的分母是样本量。样本量或方差为负时抛出异常，空分片也要检查。其余样本量为零的分片直接忽略。总样本量为零时返回 `(0, 0.0, 0.0)`。只扫描一遍，使用常数额外空间。

```python
moments([(2, 1, 1), (1, 4, 0)])
# (3, 2.0, 2.6666666666666665)
```

第一片可以是 `[0, 2]`，第二片是 `[4]`。合并后的均值是 2，离差平方和是 8。**追问** 给每个样本加上一万亿，哪些结果应该保持不变？

[方差](../../interview/amazon/07-numpy-mean-and-variance-mle.md) · [分布式数据](../../interview/amazon/17-distributed-training-data-pipeline.md)

## 4. `threshold` · 选择告警阈值

每个样本 `(score, label)` 包含一个整数分数和一个二元标签。当 `score >= cutoff` 时触发告警。触发告警的样本中，标签 1 计入真阳性数 TP，标签 0 计入误报数 FP。只能在出现过的分数中选阈值。在 `FP <= max_fp` 的前提下让 TP 最大，TP 相同时选 FP 更小的方案。返回 `(cutoff, TP, FP)`。没有可行阈值能检出正样本时，返回 `(None, 0, 0)`。预算为负或任意标签不在 `{0, 1}` 中时抛出异常。试着用一次排序和一次扫描完成。

```python
threshold([(6, 1), (8, 0), (9, 1), (6, 0)], 1)
# (9, 1, 0)
```

阈值降到 8 只会多一次误报。降到 6 时，两个同分样本一起入选，误报数超过预算。**追问** 如果团队每天最多复核 100 条告警，约束条件要怎么改？

[分类指标](../../interview/tiktok/12-mle-oral-fundamentals.md) · [实验设计](../../interview/amazon/16-search-ranking-experimentation.md)

## 5. `attention` · 带缓存的注意力

输入包括 `Q` 行、每行 `K` 个已缩放的分数，每个键对应一个标量值，另有长度为 `K` 的布尔掩码。查询对应**最后 Q 个位置**。下标从零开始。第 `i` 行只能看到满足 `keep[j]` 为真且 `j <= K - Q + i` 的键 `j`。对每行可见的分数做 softmax，返回对应值的加权和。整行都被遮挡时返回 0。要支持很大的正分数和负分数。`Q > K`、行宽不一，或分数、值、掩码的键数不一致时抛出异常。目标时间复杂度为 `O(QK)`。

```python
attention([[0, 0, 0, 99], [0, 0, 0, 0]], [1, 4, 8, 12], [False, True, True, True])
# [6.0, 8.0]
```

第 0 行对 4 和 8 取平均。分数 99 属于还看不到的未来位置。**追问** 把最后一个值改为 120，哪个输出必须保持不变？

[注意力掩码](../../interview/apple/07-transformer-attention-masks.md) · [KV 缓存](../../interview/amazon/04-multi-head-attention-kv-cache.md)

## 6. `fusion` · 合并多路候选

输入是多路召回的字符串 ID 列表。候选在某一路首次出现的名次为 `r` 时，这一路贡献 `1/r` 分，**排名从 1 开始**。同一路中的重复项仍占名次，但不再得分。跨来源累加分数，按总分降序返回最多 `k` 个不重复的 ID。精确分数相同时，按 Python 字符串升序排列。`k` 为负时抛出异常。候选池较小，可以用分数进行精确运算。

```python
fusion([["yak", "yak", "bee"], ["bee", "fox"]], 2)
# ["bee", "yak"]
```

bee 得 `4/3` 分，yak 得 `1` 分，fox 得 `1/2` 分。**追问** 如果每一路先只保留前两名，再合并，第一名可能改变吗？

[搜索召回](../../interview/apple/12-app-store-search.md) · [候选预算](../../interview/tiktok/09-dynamic-k-retrieval.md)

## 7. `asof` · 按请求时间还原特征

更新记录是 `(key, available_at, value)`，请求是 `(key, now)`。两个列表都可能乱序。对每个请求，找出在 `now` 或更早就已可用的该键最新记录。同一键在同一时刻多次写入时，以输入中最后一次为准。记录不存在、已经删除（`value is None`）或已过期（`now - available_at >= ttl`）都返回 `None`。删除后不能退回到更早的值。输出保持请求的输入顺序。`ttl` 非正时抛出异常。建好索引后，目标是每次查询只需对数时间。

```python
asof([("x", 5, 2), ("x", 0, 7), ("x", 5, 0)],
     [("x", 6), ("x", 9), ("x", 3), ("z", 4)], 4)
# [0, None, 7, None]
```

零是有效特征值。**追问** 如果特征从事件发生到实际可用要花一小时，离线拼接却直接使用事件发生时间，会有什么问题？

[快照](../../interview/apple/13-snapshot-map.md) · [需求预测](../../interview/apple/18-data-center-storage-forecasting.md)

## 8. `batches` · 规划补齐批次

输入是正整数长度组成的队列。**保持原顺序**，将其切分为若干连续的非空批次。一个包含 `m` 条记录的批次补齐后占用 `m * max_length` 个单位，不能超过 `capacity`。每批代价为补齐后的占用量加 `launch_cost`。先最小化总代价，再最小化批次数，仍相同时选字典序最小的右开端点列表。返回 `(总代价, 端点列表)`，空队列返回 `(0, [])`。容量非正、启动开销为负、长度非正，或单条记录就超过容量时抛出异常。目标是平方时间、线性额外空间。

```python
batches([4, 1, 1, 4], 8, 2)
# (16, [1, 3, 4])
```

分成 `[4]`、`[1, 1]`、`[4]` 的代价是 6 + 4 + 6。贪心地先把前一批装满，分成两批却要花 20。**追问** 如果允许先排序再分批，要保留什么信息才能按原顺序返回结果？

[补齐分批](../../interview/amazon/11-bucket-batching-dp.md) · [数据与计算](../../interview/apple/09-media-transfer-to-ml-compute.md)

## 验证练习工具

运行 `python3 practice/coding/test_check.py` 可以验证检查器和参考实现，无需加载你的答题文件。测试包括逐条扫描小规模事件流、穷举小规模阈值与分批方案，以及比较分块注意力和整段计算的结果。
