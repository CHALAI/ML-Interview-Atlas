# Amazon Interview Prep

[Study guide](../study/README.md) · [简体中文](../../amazon/README.md)

## Overview

These notes are for Applied Scientists, Research Scientists (RSs), and Machine Learning Engineers (MLEs). They also include a few software development engineer (SDE) online assessment (OA) exercises. Amazon’s official Applied Scientist guide lists the application, technical phone screens, and interview loop as the main stages. The guide describes phone screens as typically 60 minutes, with one or two depending on the role, and the loop as four 55-minute interviews. It covers problem solving and coding, depth and breadth of knowledge, a technical presentation, and behavioral discussions based on the Leadership Principles. Use your role and invitation to confirm the format. [Official Applied Scientist interview guide](https://atoz.amazon/en-us/jobs/hiring-process/interview-prep/applied-scientist)

Amazon has a separate OA guide for university SDE recruiting. Once you confirm your interview format, you can use the OA exercises, FAR paper discussion, or open-ended business discussion in these notes if they apply. The latter two formats come from individual candidate reports. The notes identify whether details such as session length, follow-up questions, and system parameters come from a report or were set for practice. [Official university SDE OA guide](https://atoz.amazon/en-us/jobs/hiring-process/online-assessment/university/software-development-engineer) · [Shared interview preparation](../README.md)

## Prepare for behavioral interviews, project deep dives, and paper discussions

- **Leadership Principles.** Choose a decision you drove, a documented failure, and a disagreement. Write up each experience using STAR and include your actions, the baseline, the result, and what you can reasonably attribute to your work. If you use the same project for Customer Obsession, Dive Deep, or Deliver Results, choose the decision and evidence that fit the follow-up. [Amazon’s official Leadership Principles](https://www.aboutamazon.com/about-us/leadership-principles) · [19 · Leadership Principles Behavioral Interviews](19-leadership-principles-behavioral.md)
- **GenAI.** Prepare three experiences covering a success, a failure, and a trade-off between approaches. Explain at which step the tool produced a result, how you verified it, and which metrics or failure cases changed your decision. For a multi-turn assistant, draw the state and tool boundaries, and explain the regression checks for timeouts and incorrect output. [18 · GenAI Use and Failure Review](18-genai-usage-behavioral.md)
- **Project deep dive.** Prepare 90-second and three-minute versions. Start with the problem, baseline, your decision, and a verifiable result, then go deeper into the data, objective function, control experiments, and deployment costs. Label observed results and capacity estimates clearly. [20 · Applied Scientist / MLE Project Deep Dive](20-ml-project-deep-dive.md)
- **Paper reading and technical discussion.** If assigned a paper, prepare an architecture diagram, the most important ablation, and a follow-up experiment with the same budget. Practice working from the paper’s evidence to decide what latency, throughput, and GPU memory measurements to take at deployment. [24 · FAR Paper Reading and Technical Discussion](24-paper-read-deepseek-v3.md)

## Coding and online assessments

- Reverse dependency graphs, propagate impact, and use topological sorting and cycle detection. [01 · Service Shutdown and Topological Sort](01-service-shutdown-topological-sort.md)
- Reproduce a bug in a small repository, narrow down the cause, and verify the fix. [02 · AI-Assisted Repository Debugging](02-ai-assistant-repo-bug-fix.md)
- Use range prefix sums for sparse coordinates and compare raw totals before taking the modulus. [03 · Maximum Money in K Consecutive Bags](03-max-money-k-consecutive-bags.md)
- Implement a fixed-window counter and discuss variable windows and late events. [06 · Recent Ad Click Counter](06-recent-ad-click-counter.md)
- Distinguish the average for direct reports from the average across all levels, and aggregate totals and headcounts in postorder. [10 · Org Chart Salary Aggregation](10-org-chart-salary-aggregation.md)
- Derive the batching recurrence, recover the bucket boundaries, and discuss the monotone convex hull trick. [11 · Dynamic Programming for GPU Document Batching](11-bucket-batching-dp.md)
- Recurse through objects and arrays, define the supported subset, and return error paths. [12 · Recursive Schema Validation](12-recursive-schema-validation.md)
- Derive a linear-time algorithm for both directions from a conservation equation. [14 · Minimum Redistribution Cost on a Ring of Warehouses](14-minimum-redistribution-cost-on-a-ring.md)
- Handle multiple decodings of the same Morse code, then enumerate word segmentations. [15 · Morse Code and Word Break](15-morse-code-word-break.md)

## Machine learning coding

- Compare full and incremental forward passes and vary the number of shared heads. [04 · Multi-Head Attention, KV Cache, and GQA](04-multi-head-attention-kv-cache.md)
- Implement process reward aggregation and within-group normalization. [05 · GRPO Notebook Exercise](05-grpo-notebook-exercise.md)
- Calculate means and variances by axis and derive the maximum likelihood denominator. [07 · NumPy Mean, Variance, and Maximum Likelihood](07-numpy-mean-and-variance-mle.md)
- Compare loop-based and vectorized resampling for the distribution of the mean and its confidence intervals. [08 · Bootstrap Means and Confidence Intervals](08-bootstrap-mean-confidence-interval.md)
- Implement numerically stable activations, normalization, and masked attention. [09 · Sigmoid, Softmax, and Attention from Scratch](09-handwrite-sigmoid-softmax-attention.md)
- Construct bidirectional paired logits and check gradients and rotation invariance. [13 · Implementing InfoNCE in PyTorch](13-handwritten-infonce-pytorch.md)

## System design and open-ended questions

- Cover the stages from retrieval through reranking and design an online experiment with shared inventory. [16 · Search Ranking and Online Experimentation](16-search-ranking-experimentation.md)
- Estimate corpus throughput and design deduplication, reproducible sharding, and training reads. [17 · Distributed Training Data Pipeline](17-distributed-training-data-pipeline.md)
- Clarify the business problem, develop a testable hypothesis, and design a minimal experiment. [25 · Open-Ended Science Application Question](25-science-application-ambiguous-problem.md)

## Technical oral interviews

- Explain attention scaling and RoPE and compare mask and cache overhead. [21 · Transformer and Attention Deep Dive](21-transformer-attention-deep-dive.md)
- Use formulas to explain assumptions behind regression, forests, optimizers, and A/B test power. [22 · Machine Learning Breadth Oral Interview](22-ml-breadth-orals.md)
- Define CTR attribution and analyze cold starts, sparse features, and how lift is measured. [23 · Music Recommendation and CTR Modeling](23-music-recommendation-ctr.md)
- Compare low-rank budgets, quantization, target layers, and adapter deployment. [26 · LoRA and PEFT Variants](26-lora-and-peft-variants.md)
- Compare token-level and sequence-level clipping, KL divergence from a reference policy, and rollout costs. [27 · PPO, GRPO, and GSPO in RLHF](27-rlhf-ppo-grpo-gspo.md)
