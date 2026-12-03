# Apple Interview Prep · 18 Data Center Storage Demand Forecasting

[Related practice and self-checks](../study/02-ml-foundations.md#1-from-array-statistics-to-reliable-evaluation)

**MLE · Senior iCloud role · 45-minute phone screen.** The source notes record one report, dated 2026-09-11. The prompt leaves the data definitions, model, and metrics open. First explain which capacity decision the forecast supports, then address a single data center, 100 data centers, and a new data center.

**Verbal exercise.** Spend one minute establishing when the forecast is issued, which data centers it covers, and what quantity it predicts. Then explain how you would use historical data to simulate one forecast issue time. The exercise below uses end-of-day storage usage. If the business needs estimates of new writes or capacity to purchase, adjust both the target and the acceptance criteria.

## One Data Center · Define the Forecast Target

Daily new writes, storage used at the end of the day, and reserved capacity measure different things. Suppose the goal is to predict end-of-day usage in TB. Define what counts toward usage (logical data or physical disk usage), the local calendar, the forecast lead time, and the capacity expansion cycle. Writes, deletions, retention policies, and migrations all affect usage. If a full data center rejects writes, observed usage and write volume may understate actual demand. Check rejected writes or the backlog separately.

- **Baselines.** Use the most recent day's value or the value from the same day last week to forecast tomorrow. If usage follows a regular cycle, try ETS. You can also train a lag-feature regression model using lagged observations, rolling statistics calculated from past data, holidays, and migration plans available at forecast time.
- **Backtesting.** Move the forecast origin forward through time. Train the model and preprocess data using only information available at each origin. A one-day forecast issued anew each day can use yesterday's actual usage. When issuing all seven days of a forecast at once, any actual usage used as a lagged feature must already be available at the issue time. Train direct models by forecast horizon or feed the model's own predictions back into a recursive forecast. [Rolling-origin time series backtesting](https://otexts.com/fpp3/tscv.html)
- **Metrics and decisions.** Use MAE to measure the average error in TB. Also measure the size of underestimates and how often capacity falls short within the lead time. Absolute error remains defined when demand is zero. If running short is more costly, try forecasting an upper quantile. Backtest the proportion of observations that fall below the forecast quantile. The cost of a capacity shortfall and the cost of spare capacity determine which quantile to use.

**From forecasting to capacity expansion.** Suppose it takes seven days to add capacity after a request. The decision depends on whether demand exceeds available capacity on any day in that window. Estimate the distribution of peak demand across the entire window or simulate demand trajectories. Then backtest how often the predicted upper bound covers the observed peak. A daily upper bound's coverage applies to that day alone. Report the number of forecast origins, coverage, and how many TB the upper bound exceeds the observed peak to compare the risk of a shortfall with the cost of reserving excess capacity.

### Python Self-Test · Compare Two Baselines on the Same Dates Using Daily Forecasts

```python
from statistics import mean


def baseline_mae(daily):
    """Use one value per day, None for missing observations, and 0 for zero demand."""
    last_errors, weekly_errors = [], []
    for target in range(7, len(daily)):
        actual = daily[target]
        last, weekly = daily[target - 1], daily[target - 7]
        if actual is None or last is None or weekly is None:
            continue
        last_errors.append(abs(actual - last))
        weekly_errors.append(abs(actual - weekly))

    if not last_errors:
        return {"days": 0, "last_mae": None, "weekly_mae": None}
    return {
        "days": len(last_errors),
        "last_mae": mean(last_errors),
        "weekly_mae": mean(weekly_errors),
    }


assert baseline_mae([0, 3, 3, 4, 5, 6, 7, 0, 2]) == {
    "days": 2, "last_mae": 4.5, "weekly_mae": 0.5,
}
assert baseline_mae([0] * 8)["weekly_mae"] == 0
assert baseline_mae([1] * 7)["days"] == 0
assert baseline_mae([2] * 6 + [None, 0])["days"] == 0
assert baseline_mae([0, 3, 3, 4, 5, 6, 7, None, 2, 4]) == {
    "days": 1, "last_mae": 2, "weekly_mae": 1,
}
```

Compare errors only on dates when both baselines can produce a forecast. In production evaluation, also report the proportion of days with a valid forecast. A method that often skips difficult dates can otherwise show a lower MAE.

## 100 Data Centers · Separate or Shared Models?

Compare a separate model for each site with a shared model using the same time cutoffs. The shared model can use features such as region, facility capacity, workload, and days since launch. Compute lags and rolling statistics separately for each site. If anomalies at a few sites degrade forecasts elsewhere, share models within workload groups or keep local models for sites with enough data. Evaluate equally weighted per-site MAE, errors by capacity bracket, and the total capacity curve. Overestimates at some sites can offset underestimates elsewhere, producing a small aggregate error. To estimate a system-wide risk quantile, preserve correlations in fluctuations across sites. Adding the sites' P90 values does not give the network's P90.

## A New Data Center · Backtest with a Held-Out Site and Prelaunch Data

Choose existing sites with similar purposes, regions, and capacities as references, or supply attributes available before launch to a shared model. Use the migration plan, ramp-up schedule, and retention rules to define low-, medium-, and high-demand scenarios. Treat scaling demand from a reference site in proportion to capacity as an assumption to validate. For backtesting, hold out one existing site's entire history to simulate a new launch. Forecast using attributes available at its original launch and data that other sites had collected by then. Compare the forecast at launch with updates after observing 7 and 30 days of usage. Identify which kinds of reference sites transfer well, then adjust using observed data.

See the previous note, [17 · ML Fundamentals and Model Debugging](17-ml-fundamentals-model-debugging.md).
