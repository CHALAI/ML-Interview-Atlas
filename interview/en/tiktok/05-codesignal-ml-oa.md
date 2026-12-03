# TikTok Interview Practice · 05 CodeSignal ML / RS Online Assessment

[Related practice and self-checks](../study/02-ml-foundations.md#2-from-a-hand-calculation-to-a-training-loop)

**MLE / RS · Hard · Online assessment.** A single report dated 2026-01-04 describes a 70-minute, 10-question assessment for a ByteDance research scientist internship. In a mock session, allow 24 minutes for the six concept questions, 8 minutes each for the hand calculation and array exercises, 12 minutes each for bagging and K-means, and 6 minutes to review.

Use the four worked exercises and interfaces below to check your understanding. When you get the actual template, check the input shapes, return types, and tie-breaking rules first.

## Q1–Q6 · Quick Concept Review

| Topic | What to check in the answer choices |
| --- | --- |
| 1 · Confusion matrix | Confirm which axis holds the true labels. Recall = `TP / (TP+FN)`, and FPR = `FP / (FP+TN)`. With 100 actual positives and 100 actual negatives, TP=91, FN=9, FP=9, and TN=91 give recall of 91% and FPR of 9%. Both meet the strict requirements of recall above 90% and FPR below 10%. A value exactly at either cutoff fails the corresponding condition. |
| 2 · Ensembles | Bagging often reduces the variance of high-variance models. Its benefit depends on how correlated their errors are. Training and inference cost more, and individual predictions become harder to explain. Voting may offer little benefit when the component models share the same systematic error. |
| 3 · Tree impurity | Entropy is `−Σ pᵢ log pᵢ`, Gini impurity is `1−Σ pᵢ²`, and the misclassification rate is `1−max(pᵢ)`. All three measure node impurity. Which ones you can use as split criteria depends on the implementation. |
| 4 · Diverging training loss | Check for an excessive learning rate and inspect feature scales, gradients, and numerical overflow. Increasing the L2 coefficient raises the curvature of the loss, so the original learning rate may become too large. Insufficient regularization more often shows up as overfitting on the validation set. Use the training curves to distinguish the cases. |
| 5 · Detecting overfitting | When training error falls and validation error starts rising, check the data split and distributions to confirm a generalization problem. Try early stopping, lower capacity, more regularization, or additional relevant data. If both training and validation performance are poor, check model expressiveness and optimization first. |
| 6 · Gradient boosting machines vs. random forests | Random forest trees typically train independently and are easy to parallelize. Gradient boosting fits the current loss's negative gradient at each round, creating a sequential dependency. Which approach is faster depends on the data, tree depth, number of rounds, and implementation. |

[scikit-learn · Decision Trees](https://scikit-learn.org/stable/modules/tree.html) · [scikit-learn · Ensemble Methods](https://scikit-learn.org/stable/modules/ensemble.html)

## Q7 · Calculate a Three-Layer Forward Pass by Hand

Use the column vector `x=[1,2]ᵀ`. The first layer has weight rows `[1,-1]` and `[2,1]` and bias `[1,-1]`. Its linear output is `[0,3]ᵀ`. The second layer has weight rows `[2,1]` and `[-1,1]` and bias `[-2,1]`. Its linear output is `[1,4]ᵀ`. The third layer has weights `[-1,0.5]` and bias 0, giving a final logit of `−1+2=1`. Apply the sigmoid only at the end to get **0.731**, rounded to three decimal places.

## Q8 · Local Peaks That Descend on Both Sides

Confirm the direction first. Here the values must strictly decrease as you **move away from the candidate peak** in either direction. Near the boundary, check the neighbors that exist within the radius. A side with no neighbors satisfies the condition. Reject the candidate if any two consecutive values along a side are equal. The direct scan takes `O(n × (1 + min(localArea,n)))` time.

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

## Q9 · Implement Bagging from Scratch

Create a fresh model instance for each fit and sample as many training rows as the original dataset contains, with replacement. At prediction time, tally votes separately for each test row. The code uses the template's `rand_index(n)` to draw uniformly random indices without extra imports. Labels can be strings or nonconsecutive integers. If labels tie for the most votes on a row, return the tied label that received its first vote earliest.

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

## Q10 · Run K-Means for a Fixed Number of Iterations from Given Centroids

In each iteration, assign points by squared L2 distance and then compute the mean of each cluster. Points and centroids share the same feature dimension. Keep the previous centroid for an empty cluster and run all `iterations`. The code returns the labels for the **final centroids** by performing one more assignment after the loop. If the template calls for the labels from before the last centroid update, return the assignments from that iteration.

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

For the previous exercise, see [04 · Maximum Catch from Diminishing-Return Fishing Ponds](04-decaying-fishing-ponds.md).
