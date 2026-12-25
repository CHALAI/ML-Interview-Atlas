# ML Interview Atlas

**A practical field guide to machine learning engineer and research scientist interviews.** Work through 73 bilingual notes across Google, Apple, TikTok, and Amazon. Each note links to exercises that ask you to use the same idea on a different problem.

[简体中文](README.zh-CN.md) · [Start the 35-minute practice session](interview/en/study/README.md) · [Browse by company](interview/en/README.md)

**[Practice online](https://chalai.github.io/ML-Interview-Atlas/)** · [Question bank](https://chalai.github.io/ML-Interview-Atlas/#bank) · [Ranking lab](https://chalai.github.io/ML-Interview-Atlas/#lab) · [Python exercises](practice/coding/README.md) · [Offline edition](https://github.com/CHALAI/ML-Interview-Atlas/releases/tag/v1.0.0)

## Try a 20-minute mock interview

Merge results from two search shards, schedule ovens with a cooldown and estimate the time saved by readers in a paired experiment. Explain your reasoning before opening the solution. Check three criteria, answer a follow-up and schedule a review.

[![A three-question practice set with an optional timer, hints and a private scratchpad](practice/atlas.en.png)](https://chalai.github.io/ML-Interview-Atlas/)

Each of the 73 notes has an original bilingual exercise. Filter by topic or company, switch languages as you practice and export your progress. For hands-on work, try [eight local Python problems](practice/coding/README.md) with starter functions, reference solutions and 71 checks. [How practice and storage work](practice/README.md)

## How many candidates should a ranker score?

A retriever returns four items in the order `a, b, c, d`. The full ranker prefers `d`, then `b`. Forwarding just two candidates cuts the scoring work in half and drops the best item. Could you tell *before* ranking which requests need a larger pool?

[![On 500 synthetic held-out requests, fixed K of 8 retained 95.8% of the full ranker's top two. The adaptive policy retained 93.3% at a mean K of 7.94.](interview/labs/retrieval-budget.en.png)](interview/labs/retrieval-budget.ipynb)

In the **retrieval budget lab**, you score the four items by hand, choose an adaptive rule on a calibration set, then inspect a held-out request where the rule misses. In this simulation the adaptive rule used nearly the same average budget as fixed K, yet its 95th-percentile request scored 15 candidates versus 8. The notebook runs with a Python 3 Jupyter kernel and the standard library. [Open the bilingual notebook](interview/labs/retrieval-budget.ipynb)

## Pick a route

| Preparing for | Start here | What to do from memory |
| --- | --- | --- |
| Coding screen | [Algorithms](interview/en/study/01-algorithms.md) · [ML foundations](interview/en/study/02-ml-foundations.md) | Trace a tiny input, implement the solution, then change one constraint and test it again. |
| ML systems interview | [System design](interview/en/study/04-ml-systems.md) · [Transformers and inference](interview/en/study/03-transformers.md) | Give the system a latency budget. Draw the request path and identify which measurements would make you change it. |
| Research or project discussion | [Project and paper practice](interview/en/study/05-interview-practice.md) | Pick one figure from your work. Explain the claim it supports and design an experiment that could overturn it. |

The company guides distinguish reported interview formats from practice assumptions. Worked examples, reference implementations, and synthetic experiments are included for rehearsal. [Google / DeepMind](interview/en/google/README.md) · [Apple](interview/en/apple/README.md) · [TikTok / ByteDance](interview/en/tiktok/README.md) · [Amazon](interview/en/amazon/README.md)
