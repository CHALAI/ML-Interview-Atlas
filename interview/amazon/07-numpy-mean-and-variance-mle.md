# Amazon 面试备考 · 07 NumPy 均值、方差与极大似然

[同类练习与自测](../study/02-ml-foundations.md#1-从数组统计到可信评估)

**RS / MLE · 现场编码**。材料记录为 2026-09-01 的一次 Applied Scientist 面试，编码后追问极大似然估计。先确认沿哪个轴归约、方差的分母和空输入怎么处理。

## 先求均值，再求离差平方和

练习假设输入为有限实数。`axis=None` 聚合全部元素，整数轴只归约该轴，支持负下标。`N` 是每次归约使用的元素数。`ddof=0` 除以 `N`，`ddof=1` 除以 `N−1`。归约长度为 0 或 `N <= ddof` 时抛出异常。

```python
import numpy as np


def mean_variance(x, axis=None, *, ddof=0):
    values = np.asarray(x, dtype=np.float64)
    if ddof not in (0, 1):
        raise ValueError("ddof must be 0 or 1")
    n = values.size if axis is None else values.shape[axis]
    if n <= ddof:
        raise ValueError("need more than ddof observations per reduction")

    mean = values.sum(axis=axis, keepdims=True) / n
    squared_deviations = np.square(values - mean)
    variance = squared_deviations.sum(axis=axis) / (n - ddof)
    return mean.squeeze(axis=axis), variance


np.testing.assert_allclose(mean_variance([1, 2, 3]), (2, 2 / 3))
np.testing.assert_allclose(mean_variance([1, 2, 3], ddof=1), (2, 1))
np.testing.assert_allclose(mean_variance([7]), (7, 0))
mean, variance = mean_variance([[1, 3], [2, 6]], axis=-1)
np.testing.assert_allclose(mean, [2, 4])
np.testing.assert_allclose(variance, [1, 4])
np.testing.assert_allclose(
    mean_variance([10**12 + 1, 10**12 + 2, 10**12 + 3]), (10**12 + 2, 2 / 3)
)

for values, ddof in (([], 0), ([7], 1)):
    with np.testing.assert_raises(ValueError):
        mean_variance(values, ddof=ddof)
```

`keepdims=True` 保留长度为 1 的归约轴，按行减均值时也能正确广播。转成浮点后先中心化再平方，避免对 `E[X²] − E[X]²` 中两个相近的大数做减法。总时间和中间数组空间都为 `O(x.size)`。

## 极大似然为什么除以 N？

以独立同分布的高斯观测为例。设方差参数为 `v > 0`，对数似然去掉常数后为 `ℓ(μ, v) = −(N/2) log(v) − Σ(xᵢ−μ)²/(2v)`。

- 对 `μ` 求导得到 `Σ(xᵢ−μ)/v`。令其为 0 得 `μ̂ = x̄`。
- 对 `v` 求导得到 `−N/(2v) + Σ(xᵢ−μ)²/(2v²)`。代入 `μ̂`，在离差平方和为正时，最大值对应 `v̂ = Σ(xᵢ−x̄)²/N`。
- 无偏估计的分母来自另一个目标。用样本均值中心化后，离差平方和的期望为 `(N−1)v`，所以当 `N > 1` 时除以 `N−1` 才使估计量的期望等于 `v`。

若所有观测相同，平方离差为 0。数值函数可以返回零方差。在只允许 `v > 0` 的高斯模型里，取 `μ = x̄` 时对数似然随 `v → 0⁺` 无界增大，因此没有合法的极大似然方差。

**追问 · 怎样汇总两批数据？** 对非空批次分别保存人数 `n`、均值 `μ` 和离差平方和 `M2`。设两批均值差为 `δ = μ₂ − μ₁`，合并后的 `M2 = M2₁ + M2₂ + δ²·n₁n₂/(n₁+n₂)`。最后用总人数扣掉 `ddof` 作分母。两批各自方差都为零时，只要均值不同，合并方差仍为正。用 `[0, 0]` 和 `[2, 2]` 自测，合并总体方差为 1。

上一题见 [06 · 广告近期点击计数](06-recent-ad-click-counter.md)。
