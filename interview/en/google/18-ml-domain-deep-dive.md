# Google Interview Prep · 18 ML Fundamentals and Research Deep Dive

[Related practice and self-checks](../study/02-ml-foundations.md#4-debug-from-shapes-and-evidence)

**ML oral exam and project follow-ups · MLE / RS**. The latest record is dated 2026-09-12 and covers phone interviews, technical screens, and on-site technical or research rounds. For a timed practice session, spend 10 minutes on your résumé, 20 on fundamentals and derivations, 15 on your specialty, and 15 on a project deep dive. Follow the format in your interview invitation for the actual round.

## Fundamentals · Prepare one diagnostic for each concept

| Question | What to cover at the whiteboard |
| --- | --- |
| Is the model underfitting or overfitting? | Compare the training curve, validation curve, and a simple baseline. If training error is also high, check optimization, features, and model capacity. If training performance is good and validation performance is poor, check for leakage, distribution differences, and sample size before deciding whether to use regularization, early stopping, or more data. |
| Why is cross-entropy common in classification? | Cross-entropy is the negative log-likelihood of the class probability model. Logistic regression predicts `sigmoid(w·x+b)`, and a threshold of 0.5 gives a linear decision boundary. Use softmax for multiclass classification. The gradient is derived below. |
| How do you choose among SGD, momentum, and Adam? | A full-batch gradient is more stable but costs more to compute per step. Mini-batches are easy to parallelize and retain some gradient noise. Momentum smooths past gradients. Adam also adjusts the step size per coordinate using the second moment. Compare learning rates, training budgets, and validation performance together. |
| Why does L1 regularization often yield exact zeros? | The subdifferential of `λ·abs(w)` at zero is `[−λ, λ]`. If the absolute loss gradient on that coordinate is at most `λ`, zero can satisfy the first-order optimality condition for that coordinate. Geometrically, the corners of the L1 constraint region lie on the coordinate axes. The L2 penalty gradient decreases continuously in magnitude as the weight approaches zero and typically produces shrinkage. |
| How do likelihood, the Bayesian posterior, and perplexity relate? | For fixed observed data, the likelihood is `p(data given θ)` as a function of the parameter. Maximum likelihood estimation chooses the parameter that maximizes it. The Bayesian posterior multiplies the likelihood by the prior and normalizes. Perplexity is `exp(mean token negative log-likelihood)`. Use the same corpus, tokenization, and counting conventions when comparing models. |

## Three whiteboard derivations

1. **Softmax and cross-entropy.** For the correct class `y`, write the loss as `logsumexp(z) − z[y]`. The derivative of the first term with respect to each logit is `p[i]`. The second term contributes `−1` for the correct class, giving `∂L/∂z[i] = p[i] − 1[i=y]`. For the binary parameter update, follow up with the SGD example in Chapter 16.
2. **Attention.** Write `Q = XWq`, `K = XWk`, and `V = XWv`, then apply softmax row by row in `softmax(QKᵀ/√d_k + mask)V`. The causal mask blocks future positions. An RNN advances one time step at a time, while a Transformer can compute all positions in parallel during training and directly connect distant tokens. Full attention still compares every pair of positions, and autoregressive generation still proceeds one token at a time. A KV cache avoids recomputing earlier keys and values. Each new query still attends to the visible cache entries, and cache space grows linearly with context length. [Attention Is All You Need](https://arxiv.org/abs/1706.03762)
3. **Residual block.** If `y = x + F(x)`, the chain rule gives `∇ₓL = ∇ᵧL + J_Fᵀ ∇ᵧL`. The first term comes from the identity branch. Draw the two backpropagation paths on the whiteboard before writing the sum of the gradients.

Use this code to check the first derivation. Subtract the largest logit first to avoid exponentiating large positive numbers directly.

```python
from math import exp, isfinite, log


def softmax_cross_entropy(logits: list[float], target: int) -> tuple[float, list[float]]:
    if not 0 <= target < len(logits) or not all(isfinite(z) for z in logits):
        raise ValueError("require finite logits and a valid class index")
    peak = max(logits)
    shifted = [z - peak for z in logits]
    weights = [exp(z) for z in shifted]
    denom = sum(weights)
    gradient = [w / denom for w in weights]
    gradient[target] -= 1
    return log(denom) - shifted[target], gradient


loss, grad = softmax_cross_entropy([1000.0, 1000.0], 0)
assert abs(loss - log(2)) < 1e-12 and grad == [-0.5, 0.5]
loss, grad = softmax_cross_entropy([1000.0, -1000.0], 1)
assert loss == 2000.0 and grad == [1.0, -1.0]
```

## Practice follow-ups in your specialty

| Specialty | Common follow-ups |
| --- | --- |
| LLM / NLP | Which parameters do full fine-tuning, LoRA, adapters, and prefix tuning update? LoRA expresses the update as a product of low-rank matrices. During training, BPE repeatedly merges frequent adjacent symbols. BERT's WordPiece tokenizer prefers the longest matching vocabulary piece when segmenting a word. SentencePiece can train BPE or Unigram models directly on raw text. At sampling time, temperature scales the logits, top-k limits the number of candidates, and top-p keeps the shortest prefix whose cumulative probability reaches the threshold. For MoE, expect follow-ups on routing, load balancing, and communication. Explain when to use RAG to bring in external facts and when changing the prompt or training for a different model behavior is sufficient. [LoRA](https://arxiv.org/abs/2106.09685) · [BERT tokenization implementation](https://github.com/google-research/bert/blob/master/tokenization.py) · [SentencePiece](https://github.com/google/sentencepiece) |
| Recommendations | Use Chapter 16 to practice two-tower retrieval and ranking, cold start, and exposure bias. Then compare ANN and LSH in terms of recall, latency, dimensionality, and indexing cost. Calibrate thresholds using errors verified through manual review, and watch for selection bias in appeal samples. |
| Computer vision | Compare the local interactions of CNNs with the global interactions of ViTs, their training data needs, and their cost at high resolutions. Explain how product quantization uses subspace codebooks to compress retrieval vectors and why you need to measure any speedups from model quantization or pruning on the target hardware. |

**Post-training and probability derivations.** SFT learns from demonstrations, and preference optimization learns from preference signals. Reward-based RL can use verifiable task outcomes. In the outcome-reward version of GRPO, sample multiple responses to the same prompt and use the mean and standard deviation of the group rewards to compute relative advantages. The update uses the ratio of probabilities under the new and old policies. The original method uses clipping and a KL term relative to a reference policy. Importance sampling reweights samples by the ratio of the target and sampling probabilities. It requires the sampling distribution to cover the target distribution. If a reward model checks only for keywords, the model may repeat them to score points. Test this failure mode with independent verifiers, manual spot checks, and examples designed to test the reward's limits. Pipeline parallelism places different model layers on different devices and uses microbatches to reduce idle time. Expect follow-ups on device memory, cross-device communication, and pipeline bubbles. [DeepSeekMath / GRPO](https://arxiv.org/abs/2402.03300)

**VAE derivation at the whiteboard.** Write out `ELBO = E_q[log p(x|z)] − KL(q(z|x) || p(z))`. It follows from `log p(x) = ELBO + KL(q(z|x) || p(z|x))`. The nonnegative KL term makes the ELBO a lower bound. The reconstruction term rewards fitting the observed data, and the KL term regularizes the latent distribution. For a Gaussian latent variable, write `z = μ + σ⊙ε`, where `ε ~ N(0,I)`. The randomness comes from a fixed distribution, so gradients can flow back to `μ, σ`. A standard autoencoder uses deterministic encoding. A VQ-VAE maps latent variables to a discrete codebook. [Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114)

## 15-minute project deep dive

Bring one or two projects you worked on and be ready to answer these questions for each. What were the problem and the baseline? Why did this model fit better than two alternatives? Which ablations or data slices supported your conclusions? Which attempt failed, and how would you test the next step? For RS interviews, also practice discussing hypotheses, related work, and experiments that could overturn your conclusion. For MLE interviews, also practice discussing deployment costs and fallbacks.

**Connect a concept to evidence.** Pick a plot from your own training or evaluation work. Use one equation to explain an anomaly on the plot, then give an alternative explanation for the same pattern and identify a data slice that could distinguish the two. For example, if validation loss rises, evaluate data from the original source and from new sources separately. Compare results before and after early stopping, then assess whether the main issue is overfitting or a shift in data sources.

See the previous chapter, [17 · Behavioral Interview (Googliness)](17-googliness-behavioral.md). For a recommendation modeling example, see [16 · ML System Design](16-ml-system-design.md).
