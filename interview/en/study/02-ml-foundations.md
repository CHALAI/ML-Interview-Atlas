# Machine Learning Foundations and Practice

[Study guide](README.md) · [简体中文](../../study/02-ml-foundations.md)

Work through the four sections in order. Spend 25–40 minutes per section on the core material on your first pass. Before looking at the code, write down the input shapes, expected output, and one edge case. Close the solution before trying the transfer exercise, then turn any counterexample you missed into a test. Do the extensions once you can solve the core exercises unaided.

## 1. From array statistics to reliable evaluation

- **Core** [Amazon · NumPy Mean, Variance, and Maximum Likelihood](../amazon/07-numpy-mean-and-variance-mle.md) → [Amazon · Bootstrapping a Confidence Interval for the Mean](../amazon/08-bootstrap-mean-confidence-interval.md). Compute the mean and variance of a vector, then make each row of a matrix one resample and take its mean with `axis=1`. Explain what the variance measures, what the uncertainty in the mean represents, and what unit you resample.
- **Extension** [TikTok · MLE Fundamentals Oral Exam](../tiktok/12-mle-oral-fundamentals.md) starts with classification metrics. Compute them by hand and explain how a threshold changes precision and recall. For [Apple · Data Center Storage Demand Forecasting](../apple/18-data-center-storage-forecasting.md), switch to a temporal split and state which features are available at each forecast origin.

**Transfer exercise.** Compare `ddof=0` and `ddof=1` on `[1, 3]`. Enumerate the four equally likely ordered bootstrap samples and check that a vectorized implementation and a loop return the same mean for each. If each user contributes multiple click records and you want uncertainty for a difference in user means, should you resample users or clicks?

<details>
<summary>Check your result</summary>

The mean is `2` and the variances are `1` and `2`, respectively. The four bootstrap means are `[1, 2, 2, 3]`. If users are independent and clicks within a user may be correlated, resample users and keep their records together. For demand forecasting, evaluation also has to preserve temporal order.

</details>

## 2. From a hand calculation to a training loop

- **Core** [Apple · Vectorized K-Means](../apple/08-vectorized-kmeans.md). Start with loops for point assignments and centroid updates, then vectorize. Label the shapes of points, centers, and distances. Decide how to handle empty clusters and when to assign the final labels.
- **Extension** [Amazon · Machine Learning Breadth Questions](../amazon/22-ml-breadth-orals.md) has three useful verbal comparisons. Explain assignment and update in K-means, gradient updates in logistic regression, and independent fits in random forests. For [TikTok · CodeSignal ML / RS Online Assessment](../tiktok/05-codesignal-ml-oa.md), first time yourself on Q9 Bagging and Q10 K-means, then try the full set.

**Transfer exercise.** Work through one K-means iteration for points `[0, 2, 10, 12]` and initial centers `[0, 10]`. For a bagging fit on the same four rows, suppose you draw indices `[0, 0, 2, 2]`. Identify the out-of-bag rows and explain why the fit preserves repeated draws.

<details>
<summary>Check your result</summary>

The final labels are `[0, 0, 1, 1]`, the centers are `[1, 11]`, and the sum of squared distances is `4`. The sampled values are `[0, 0, 10, 10]`, and the out-of-bag indices are `{1, 3}`. A repeated draw gives that row more weight in this fit. The out-of-bag prediction for a row uses only models that were trained without it.

</details>

## 3. From similarity ranking to learning embeddings

- **Core** [Apple · Bag-of-Words Similarity Search](../apple/02-bag-of-words-search.md) → [Apple · Query Image Similarity Search](../apple/03-query-image-similarity-search.md). First rank term-count vectors, then take the vectors from an image encoder. Keep the same cosine scoring and top-K checks.
- **Extension** [Amazon · Implementing InfoNCE in PyTorch](../amazon/13-handwritten-infonce-pytorch.md) uses pairs within a batch to turn scoring into a training objective. [Apple · Online Text Classification and Word Embedding Updates](../apple/05-online-token-classification.md) supervises the class of each text. Explain how the labels, updates, and evaluation differ.

**Transfer exercise.** Rank candidates `a=(3,0)` and `b=(4,3)` for query `q=(1,0)`, first by dot product and then by cosine. Now use queries `[(1,0),(0,1)]` and keys `[(3,0),(0,2)]` as two contrastive pairs, with matching indices as positives and temperature `1` after normalization. Write the logits and labels, then run `backward()`.

<details>
<summary>Check your result</summary>

The dot products are `3, 4` and the cosine scores are `1, 0.8`, so the top candidate changes. The normalized logits form a `2×2` identity matrix and the labels are `[0, 1]`. Cross-entropy in either direction is `log(1 + exp(-1)) ≈ 0.3133`. Enable gradients on the input tensors and verify that the gradients exist and are finite. Check for false negatives if a batch contains synonymous captions or duplicate images.

</details>

## 4. Debug from shapes and evidence

- **Core** [Apple · Image Filtering from Scratch](../apple/06-image-filter-from-scratch.md) → [Apple · U-Net Debugging](../apple/04-unet-debugging.md). Take the output shape you calculated for one sliding window operation and trace it through an encoder, decoder, and segmentation target. Identify the first tensor that violates the expected shape.
- **Extension** [Apple · ML Fundamentals and Model Debugging](../apple/17-ml-fundamentals-model-debugging.md) investigates an online regression using traffic slices and replay. In [Google · ML Fundamentals and Research Deep Dive](../google/18-ml-domain-deep-dive.md), pick a derivation related to one of your projects and propose an experiment to rule out an alternative explanation.

**Transfer exercise.** A three-class segmentation batch contains two `6×7` single-channel images. Apply two consecutive `3×3` valid convolutions with stride 1, followed by a `1×1` classification head. Write the shapes of the logits and integer class targets for cross-entropy. Assume the original targets match the input image size and are centered. How should you crop them?

<details>
<summary>Check your result</summary>

The spatial sizes are `6×7 → 4×5 → 2×3`. The `1×1` head preserves them, so the NCHW logits have shape `(2, 3, 2, 3)`. The class-index targets have shape `(2, 2, 3)`. Crop 2 pixels from each side of the original target. If the shapes are correct and a metric still drops, compare predictions and target alignment on identical inputs before and after the change, then break down results by source.

</details>
