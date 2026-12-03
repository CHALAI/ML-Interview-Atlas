# TikTok 面试备考 · 05 CodeSignal ML / RS 综合 OA

[同类练习与自测](../study/02-ml-foundations.md#2-从手算更新到训练循环)

**MLE / RS · Hard · OA**。材料标为 2026-01-04 的单次报告，ByteDance RS 实习测评为 70 分钟、10 题。模拟时可给六道概念题 24 分钟，纸算和数组题各 8 分钟，Bagging 和 K-Means 各 12 分钟，最后留 6 分钟检查。

以下四个算例和接口用于自测，拿到实际模板后先看输入形状、返回类型和同分规则。

## Q1–Q6 · 概念速查

| 题目 | 拿到选项先查什么 |
| --- | --- |
| 1 · 混淆矩阵 | 先确认哪一轴是真实标签。Recall = `TP / (TP+FN)`，FPR = `FP / (FP+TN)`。真实正负各 100，TP=91、FN=9、FP=9、TN=91 时是 91% 和 9%，满足严格不等式。刚好 90% 或 10% 不满足 |
| 2 · Ensemble | Bagging 往往能降低高方差模型的方差，收益取决于模型误差相关性。训练／推理开销会上升，也更难逐个解释。如果子模型共享同一种系统性错误，投票未必有收益 |
| 3 · 树的不纯度 | Entropy 是 `−Σ pᵢ log pᵢ`，Gini 是 `1−Σ pᵢ²`，分类错误率是 `1−max(pᵢ)`。三种都可表示节点不纯度，实际训练支持哪些分裂准则看实现 |
| 4 · 训练 loss 发散 | 优先检查学习率过大、特征尺度、梯度与溢出。增大 L2 系数会提高损失曲率，原学习率因此可能过大。正则不足更常表现为验证集过拟合，结合训练曲线判断 |
| 5 · 识别过拟合 | 训练误差下降且验证误差回升时，先核对切分和分布，确认泛化问题。可以早停、降低容量、加正则或补适当的数据。训练和验证都差时，先查模型表达与优化 |
| 6 · GBM 与随机森林 | 随机森林的树通常独立训练，容易并行。Boosting 按轮拟合当前损失的负梯度，轮次有顺序依赖。哪一个更快仍取决于数据、树深、轮数和实现 |

参考 [scikit-learn · 决策树](https://scikit-learn.org/stable/modules/tree.html) 与 [scikit-learn · 集成方法](https://scikit-learn.org/stable/modules/ensemble.html)。

## Q7 · 纸算三层前向

练习用列向量 `x=[1,2]ᵀ`。第一层权重行为 `[1,-1]` 和 `[2,1]`，偏置 `[1,-1]`，线性输出为 `[0,3]ᵀ`。第二层权重行为 `[2,1]` 和 `[-1,1]`，偏置 `[-2,1]`，线性输出为 `[1,4]ᵀ`。第三层权重为 `[-1,0.5]`，偏置 0，所以最终 logit 为 `−1+2=1`。只在最后用 sigmoid，结果四舍五入到三位小数为 **0.731**。

## Q8 · 两侧逐步下降的局部峰值

先确认方向。这里是从候选峰值**向两侧走**都严格下降，半径不足时只检查存在的邻居，空的一侧自然满足。遇到相等值也要判失败。直接扫描耗时 `O(n × (1 + min(localArea,n)))`。

```python
def local_maxima(rawData, localArea):
    if localArea < 0:
        raise ValueError("localArea must be nonnegative")

    def descends(start, step):
        prev = start
        for distance in range(1, localArea + 1):
            nxt = start + distance * step
            if not 0 <= nxt < len(rawData):
                break
            if rawData[prev] <= rawData[nxt]:
                return False
            prev = nxt
        return True

    return [i for i in range(len(rawData)) if descends(i, -1) and descends(i, 1)]


assert local_maxima([5, 4, 1, 2, 3], 2) == [0, 4]
assert local_maxima([1, 2, 2, 1], 1) == []
assert local_maxima([8], 3) == [0]
assert local_maxima([8, 8], 0) == [0, 1]
```

## Q9 · 从零写 Bagging

每个模型都新建一个实例，从训练集中有放回抽取与原训练集等量的样本。预测时按测试行分别投票。下面用模板提供的 `rand_index(n)` 抽均匀下标，无需额外导入。标签可为字符串或非连续整数，同票时取当前样本上最先投票的并列标签。

```python
def fit_bagging(X, y, count, make_model, rand_index):
    if len(X) == 0 or len(X) != len(y) or count <= 0:
        raise ValueError("expected nonempty matched training data and at least one model")
    models = []
    for _ in range(count):
        sample = [rand_index(len(X)) for _ in range(len(X))]
        model = make_model()
        model.fit([X[i] for i in sample], [y[i] for i in sample])
        models.append(model)
    return models


def predict_bagging(models, X):
    if not models:
        raise ValueError("at least one fitted model is required")
    predictions = [model.predict(X) for model in models]
    if any(len(labels) != len(X) for labels in predictions):
        raise ValueError("expected one prediction per input row")
    result = []
    for votes in zip(*predictions):
        counts = {}
        for label in votes:
            counts[label] = counts.get(label, 0) + 1
        result.append(max(counts, key=counts.get))
    return result


class FirstLabel:
    def fit(self, X, y):
        self.label = y[0]

    def predict(self, X):
        return [self.label] * len(X)


draws = iter([0, 0, 1, 1, 1, 0])
models = fit_bagging([[0], [1]], ["a", "b"], 3, FirstLabel, lambda n: next(draws))
assert [model.label for model in models] == ["a", "b", "b"]
assert predict_bagging(models, [[9], [8]]) == ["b", "b"]
```

## Q10 · 从给定质心做固定轮次 K-Means

每轮先按平方 L2 分配，再按簇求均值。样本和质心采用相同维度。空簇保留旧质心，跑满 `iterations`。这里约定返回**最终质心**对应的标签，退出后多做一次分配。若模板明确要最后一轮更新前的标签，返回那一轮分配即可。

```python
def kmeans_labels(X, k, initial_centroids, iterations):
    centers = [list(c) for c in initial_centroids]
    if k <= 0 or len(centers) != k or iterations < 0:
        raise ValueError("invalid centers or iteration count")
    width = len(centers[0])
    if width == 0 or any(len(c) != width for c in centers) or any(len(row) != width for row in X):
        raise ValueError("expected a common positive feature dimension")

    def closest(row):
        return min(range(k), key=lambda j: sum((x - c) ** 2 for x, c in zip(row, centers[j])))

    for _ in range(iterations):
        sums = [[0.0] * width for _ in range(k)]
        counts = [0] * k
        for row in X:
            j = closest(row)
            counts[j] += 1
            for d, value in enumerate(row):
                sums[j][d] += value
        centers = [
            [value / count for value in totals] if count else old
            for totals, count, old in zip(sums, counts, centers)
        ]

    return [closest(row) for row in X]


points = [[0], [2], [8], [10]]
assert kmeans_labels(points, 2, [[8], [10]], 0) == [0, 0, 0, 1]
assert kmeans_labels(points, 2, [[8], [10]], 1) == [0, 0, 1, 1]
assert kmeans_labels([[2], [2]], 2, [[2], [99]], 3) == [0, 0]
try:
    kmeans_labels([[2, 9]], 1, [[2]], 0)
except ValueError:
    pass
else:
    raise AssertionError("ragged feature dimensions must be rejected")
```

上一题见 [04 · 递减收益鱼塘的最大渔获](04-decaying-fishing-ponds.md)。
