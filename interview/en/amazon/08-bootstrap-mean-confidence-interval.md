# Amazon Interview Prep · 08 Bootstrapping a Confidence Interval for the Mean

[Related practice and self-checks](../study/02-ml-foundations.md#1-from-array-statistics-to-reliable-evaluation)

**RS / MLE · Medium · Phone screen.** Based on a single report dated August 14, 2026. Agree on a one-dimensional sample of finite values, the number of resamples `B`, the confidence level, and the random seed. This exercise assumes independent and identically distributed observations and uses a percentile interval.

## From a loop to NumPy

Given `n` observations, draw `n` indices with replacement from the original sample and compute the mean of the resample. Repeat `B` times to obtain the bootstrap distribution of the mean. With the indices in a `[B, n]` matrix, each row represents one resample, so take the mean of each row. For a 95% interval, use the 2.5th and 97.5th percentiles of those means. Under suitable conditions, if you repeat this entire procedure on fresh samples, about 95% of the resulting intervals should contain the true population mean. Actual coverage can differ for finite samples. [Efron · Nonparametric Confidence Intervals](https://epubs.siam.org/doi/10.1137/1.9781611970319.ch10)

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

# Use the same seed to generate matching indices, then compute each row separately.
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

Resampling and computing the means take `O(Bn)` time. Materializing both the indices and the sampled values uses `O(Bn)` extra space. For large samples, generate the indices in batches, discard each batch's matrix after computing its means, and take the percentiles of the `B` retained means at the end.

**Check by hand.** For the sample `[0, 2]`, the four equally likely ordered resamples give means `[0, 1, 1, 2]`. Use it to verify that the code can draw the same index twice and to see why a percentile interval can reach the original sample extremes when the sample is small. If the sample contains a single value, the interval collapses to that value. A single observation gives no information about population variability through resampling.

## Which statistics can you bootstrap?

- **Mean and variance.** With independent and identically distributed observations and finite population variance, the ordinary bootstrap usually approximates the sampling variability of the mean. Standard asymptotic inference for the sample variance also requires a finite fourth moment. Small samples, heavy tails, and rare events can cause the original sample to understate population variability. Increasing `B` mainly reduces the Monte Carlo error of resampling.
- **Median.** The ordinary bootstrap can work when there is a unique population median and the population density is continuous and positive near it. With highly discrete data or few observations near the median, the interval can change abruptly or collapse, depending on the target distribution. [Efron · Bootstrap Methods](https://doi.org/10.1214/aos/1176344552)
- **Minimum and maximum.** When you estimate the upper endpoint of a continuous population with the sample maximum, all resamples draw from the original sample's range. If that maximum is unique, about 63% of the resamples include it at least once and have the same maximum. The upper endpoint of a percentile interval computed directly from these maxima cannot exceed the original maximum. [Bickel and Freedman · Counterexample using the sample maximum](https://doi.org/10.1214/aos/1176345637)
- **Dependent observations.** Consider resampling by user when each user has several observations. For time series, consider block resampling to preserve local dependence. Identify the independent sampling units before choosing how to construct the interval.

Previous exercise → [07 · NumPy Mean, Variance, and Maximum Likelihood](07-numpy-mean-and-variance-mle.md).
