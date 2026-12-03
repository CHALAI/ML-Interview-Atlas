# 机器学习基础与实作

[学习路线](README.md) · [English](../en/study/02-ml-foundations.md)

按下面四节练，每节先用 25–40 分钟做核心练习。看代码之前先写输入形状、预期输出和一个边界用例。合上参考解后做迁移练习，把出错的反例加进自己的测试。第一次只做核心；补练适合已能独立完成核心的读者。

## 1. 从数组统计到可信评估

- **核心** [Amazon · NumPy 均值、方差与极大似然](../amazon/07-numpy-mean-and-variance-mle.md) → [Amazon · Bootstrap 均值置信区间](../amazon/08-bootstrap-mean-confidence-interval.md)。先对一维数组求均值和方差，再让二维数组的每一行代表一次重采样，用 `axis=1` 求每行均值。分别说明方差、均值的不确定性和重采样的单位。
- **补练** [TikTok · MLE 基础口试](../tiktok/12-mle-oral-fundamentals.md) 先做分类指标的手算，再练阈值怎样改变 precision 和 recall。[Apple · 数据中心存储需求预测](../apple/18-data-center-storage-forecasting.md) 换成按时间切分，写清每次预测时哪些特征已经可用。

**迁移练习。** 用 `[1, 3]` 对照 `ddof=0` 与 `ddof=1`。列出四种有序的等概率 bootstrap 样本，断言向量化实现和循环版得出的均值逐一相同。若每位用户有多条点击记录，想估计用户均值差的不确定性，你会抽用户还是抽点击？

<details>
<summary>核对结果</summary>

均值为 `2`，两种方差分别为 `1` 和 `2`。四个重采样均值为 `[1, 2, 2, 3]`。假设用户之间独立、用户内的点击可能相关，按用户重采样并保留该用户的所有记录。预测未来需求时，评估还需要保留时间顺序。

</details>

## 2. 从手算更新到训练循环

- **核心** [Apple · 向量化 K-means](../apple/08-vectorized-kmeans.md)。先写逐点分配、逐簇更新的循环版，再向量化。标明点、中心、距离矩阵的形状，明确空簇和最终一次分配的约定。
- **补练** [Amazon · 机器学习广度口试](../amazon/22-ml-breadth-orals.md) 把 K-means 的分配与更新、逻辑回归的梯度更新、随机森林的独立拟合各口述一遍。[TikTok · CodeSignal ML / RS 在线测评](../tiktok/05-codesignal-ml-oa.md) 先计时写 Q9 Bagging 和 Q10 K-means，再做整套题。

**迁移练习。** 用点 `[0, 2, 10, 12]` 和初始中心 `[0, 10]` 手算一轮 K-means。对同四行数据做一次 Bagging，指定抽样下标 `[0, 0, 2, 2]`，找出该模型的袋外样本，并解释为什么抽样时要保留重复项。

<details>
<summary>核对结果</summary>

最终标签为 `[0, 0, 1, 1]`，中心为 `[1, 11]`，平方距离和为 `4`。抽样选中的是 `[0, 0, 10, 10]`，袋外下标是 `{1, 3}`。每次抽样的重复项会增加该行在本次拟合中的权重。计算袋外预测时，一个样本只使用没有训练过它的模型。

</details>

## 3. 从相似度排序到训练向量

- **核心** [Apple · 词袋相似度搜索](../apple/02-bag-of-words-search.md) → [Apple · 图像相似搜索](../apple/03-query-image-similarity-search.md)。先用词频向量实现排序，再把向量来源换成图像编码器。保留同一套余弦打分和 Top-K 检查。
- **补练** [Amazon · 手写 InfoNCE](../amazon/13-handwritten-infonce-pytorch.md) 用批内正负对把打分变成训练目标。[Apple · 在线文本分类和词向量更新](../apple/05-online-token-classification.md) 则监督单条文本的类别；解释两者的标签、更新步骤和评估有何不同。

**迁移练习。** 用查询 `q=(1,0)` 对候选 `a=(3,0)`、`b=(4,3)` 排序，先用点积，再用余弦。接着做两对样本的对比学习，查询为 `[(1,0),(0,1)]`，键为 `[(3,0),(0,2)]`，同下标为正对，归一化后取温度 `1`。写出 logits 和标签，再跑 `backward()`。

<details>
<summary>核对结果</summary>

点积为 `3, 4`，余弦为 `1, 0.8`，所以首名互换。两对样本的归一化 logits 是 `2×2` 单位矩阵，标签为 `[0, 1]`。两个方向的交叉熵均为 `log(1 + exp(-1)) ≈ 0.3133`。让输入张量可求导，检查梯度存在且有限。带同义标题或重复图片的批次需要检查假负例。

</details>

## 4. 用形状和证据定位故障

- **核心** [Apple · 从零实现图像滤波](../apple/06-image-filter-from-scratch.md) → [Apple · U-Net 调试](../apple/04-unet-debugging.md)。把手算单层窗口的输出形状扩展到编码器、解码器和分割标签，找出第一个不一致的张量。
- **补练** [Apple · ML 基础与模型排障](../apple/17-ml-fundamentals-model-debugging.md) 练习用流量切片和回放定位线上回归。[Google · ML 基础与研究深挖](../google/18-ml-domain-deep-dive.md) 选一道与你项目相关的推导，再提出一个能排除备选解释的实验。

**迁移练习。** 一个三分类分割批次包含两张 `6×7` 单通道图。两个连续的 `3×3` valid 卷积，stride 都为 1，之后接一个 `1×1` 分类头。写出 logits 形状及配合交叉熵使用的整数标签形状。原标签和原图等大，且中心对齐，应如何裁剪？

<details>
<summary>核对结果</summary>

空间尺寸依次为 `6×7 → 4×5 → 2×3`。`1×1` 头保留空间尺寸，NCHW 的 logits 为 `(2, 3, 2, 3)`。类别索引标签为 `(2, 2, 3)`，原标签四边各裁掉 2 个像素。若形状都正确但指标走低，固定输入对比变更前后的预测和标签对齐，再按样本来源切片排查。

</details>
