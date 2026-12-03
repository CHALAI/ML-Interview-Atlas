# Amazon Interview Prep · 07 NumPy Mean, Variance, and Maximum Likelihood

[Related practice and self-checks](../study/02-ml-foundations.md#1-from-array-statistics-to-reliable-evaluation)

**RS / MLE · Live coding.** An Applied Scientist interview report dated September 1, 2026 describes a maximum likelihood follow-up after the coding exercise. First confirm the reduction axis, the variance denominator, and how to handle empty inputs.

## Compute the mean, then sum the squared deviations

Assume finite real-valued inputs. With `axis=None`, reduce over all elements. An integer reduces only the named axis and can be negative. Let `N` be the number of elements in each reduction. Divide by `N` for `ddof=0` and by `N−1` for `ddof=1`. Raise an exception when the reduction is empty or `N <= ddof`.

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

`keepdims=True` preserves the reduced axis with length 1 so the mean broadcasts correctly when, for example, you subtract it row by row. Convert to floating point and center the values before squaring to avoid subtracting two large, nearly equal values in `E[X²] − E[X]²`. Runtime and temporary array space are both `O(x.size)`.

## Why does maximum likelihood divide by N?

Consider independent and identically distributed Gaussian observations. With variance parameter `v > 0`, the log-likelihood up to an additive constant is `ℓ(μ, v) = −(N/2) log(v) − Σ(xᵢ−μ)²/(2v)`.

- Differentiating with respect to `μ` gives `Σ(xᵢ−μ)/v`. Setting it to zero gives `μ̂ = x̄`.
- Differentiating with respect to `v` gives `−N/(2v) + Σ(xᵢ−μ)²/(2v²)`. Substitute `μ̂`. If the sum of squared deviations is positive, the maximum occurs at `v̂ = Σ(xᵢ−x̄)²/N`.
- The unbiased estimator uses a denominator chosen to make its expectation equal to `v`. After centering at the sample mean, the expected sum of squared deviations is `(N−1)v`. Divide by `N−1` when `N > 1`.

If every observation is identical, the sum of squared deviations is zero and the numerical function can return a variance of zero. In the Gaussian model restricted to `v > 0`, fixing `μ = x̄` makes the log-likelihood grow without bound as `v → 0⁺`, so a maximum likelihood estimate of the variance does not exist.

**Follow-up · How do you combine two batches?** Store the count `n`, mean `μ`, and sum of squared deviations `M2` for each nonempty batch. Let `δ = μ₂ − μ₁` be the difference between the two means. Then the combined `M2 = M2₁ + M2₂ + δ²·n₁n₂/(n₁+n₂)`. Divide by the combined count minus `ddof`. Two batches with zero variance can still have positive combined variance if their means differ. Try `[0, 0]` and `[2, 2]`. Their combined population variance is 1.

Previous exercise → [06 · Counting Recent Ad Clicks](06-recent-ad-click-counter.md).
