# Amazon 面试备考 · 08 Bootstrap 均值与置信区间

[同类练习与自测](../study/02-ml-foundations.md#1-从数组统计到可信评估)

**RS / MLE · Medium · 电面**。材料为 2026-08-14 的单次记录。先约定一维有限数值样本、重采样次数 `B`、置信水平和随机种子。以下练习假设观测独立同分布，区间采用 percentile 方法。

## 从循环到 NumPy

原样本有 `n` 条观测。每轮从它的 `n` 个下标里有放回抽取 `n` 次，再计算这轮的均值。重复 `B` 轮，得到均值的 bootstrap 分布。把它写成形状为 `[B, n]` 的下标矩阵后，每一行就是一轮抽样，沿行求均值即可。对于 95% 区间，取这些均值的 2.5% 和 97.5% 分位数。在适用条件下，用新样本重复这个流程，得到的许多区间应有约 95% 覆盖真实总体均值。有限样本的实际覆盖率可能偏离。 [Efron · Nonparametric Confidence Intervals](https://epubs.siam.org/doi/10.1137/1.9781611970319.ch10)

```python
import numpy as np


def bootstrap_mean_ci(sample, draws=10_000, confidence=0.95, *, seed=None):
    values = np.asarray(sample, dtype=np.float64)
    if values.ndim != 1 or values.size == 0 or not np.isfinite(values).all():
        raise ValueError("expected a nonempty one-dimensional finite sample")
    if draws < 1 or not 0 < confidence < 1:
        raise ValueError("draws must be positive and confidence must be in (0, 1)")

    rng = np.random.default_rng(seed)
    indices = rng.integers(values.size, size=(draws, values.size))
    means = values[indices].mean(axis=1)
    tail = (1 - confidence) / 2
    lo, hi = np.quantile(means, [tail, 1 - tail])
    return means, (float(lo), float(hi))


sample = np.array([2.0, 4.0, 9.0])
draws, seed = 4_000, 7
means, interval = bootstrap_mean_ci(sample, draws=draws, seed=seed)

# 循环版用同一随机种子生成同样的下标，再逐行计算。
indices = np.random.default_rng(seed).integers(sample.size, size=(draws, sample.size))
loop_means = np.empty(draws)
for i, row in enumerate(indices):
    loop_means[i] = sample[row].mean()
np.testing.assert_array_equal(means, loop_means)
np.testing.assert_allclose(interval, np.quantile(loop_means, [0.025, 0.975]))

constant_means, constant_interval = bootstrap_mean_ci([5, 5, 5], draws=100, seed=0)
np.testing.assert_array_equal(constant_means, np.full(100, 5.0))
assert constant_interval == (5.0, 5.0)
```

取样和求均值耗时 `O(Bn)`，同时物化下标和取样值需要 `O(Bn)` 额外空间。大样本可分批生成下标，每批求完均值就丢弃原矩阵，最后对保留的 `B` 个均值取分位数。

**纸算自测。** 原样本为 `[0, 2]` 时，四种等概率的有序重采样给出均值 `[0, 1, 1, 2]`。用它核对代码是否允许抽到同一个下标两次，以及 percentile 区间在小样本中为何可能直接落在样本极端值。若样本只有一个值，区间会退化到这个值，抽样本身没有提供总体变异信息。

## 哪些统计量值得重采样？

- **均值和方差。** 独立同分布且总体方差有限时，普通 bootstrap 通常能近似均值的抽样波动。样本方差的常规渐近推断还需要有限四阶矩。小样本、重尾、罕见事件都可能让原样本低估总体波动。提高 `B` 主要降低重采样的蒙特卡洛误差。
- **中位数。** 唯一的总体中位数附近有连续且正的密度时，普通 bootstrap 可以工作。数据非常离散、中位数附近样本少时，区间可能跳变或退化，需要看目标分布。 [Efron · Bootstrap Methods](https://doi.org/10.1214/aos/1176344552)
- **最小值、最大值。** 用样本最大值估计连续总体的上端点时，每次重采样都只能取到原样本范围内的值。若最大值唯一，约 63% 的重采样会至少抽到它，得到同一个最大值。由这些最大值直接构造 percentile 区间，区间上端也无法超过原样本最大值。 [Bickel 与 Freedman · 最大值反例](https://doi.org/10.1214/aos/1176345637)
- **相关样本。** 同一用户的多条观测应考虑按用户成组重采样。时间序列可考虑分块抽样来保留局部相关性。先确定独立的抽样单位，再决定怎么构造区间。

上一题见 [07 · NumPy 均值、方差与极大似然](07-numpy-mean-and-variance-mle.md)。
