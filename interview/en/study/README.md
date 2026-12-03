# MLE and RS Study Guide

[简体中文](../../study/README.md) · [Browse by company](../README.md)

Start with the session below. If you already know BFS, pick a chapter and try its first core exercise. The guide covers all 73 interview notes, and you can study each chapter on its own.

## First session · Use BFS on two problems in 35 minutes

You can start with Python loops and sets. No packages to install. If this is your first queue, use `collections.deque`: `append` adds to the back and `popleft` removes from the front.

1. **5 minutes to work by hand.** Draw the grid below. `1` is land and `0` is water. Connect land cells only up, down, left, and right. Count the islands, then count again after turning `(1, 2)` into land. Use zero-based indices.

   ```text
   1 0 1
   1 1 0
   0 0 1
   ```

2. **15 minutes to code.** Write `count_islands(grid)` with a queue. When you find unvisited land, start there and mark its component. Add one all-water case and one case with just two diagonal land cells. Compare your first attempt with [Number of Islands](../google/03-number-of-islands.md).
3. **10 minutes to change the problem.** In `S..T....S`, both `S` cells send a signal at once. Moving one cell takes one unit of time. When does `T` get the signal? What changes if the second cell from the left becomes a blocker `B`? Adapt your queue-based solution, then read [Multi-Source BFS](../google/14-multi-source-bfs.md).
4. **5 minutes to review.** Close the notes. Explain why you mark a node when you enqueue it and when you need to enqueue all sources together. Try both prompts from memory the next day.

<details>
<summary>Check your results</summary>

The grid has 3 islands before the addition and 1 afterward. All water gives 0, and `[[1, 0], [0, 1]]` has 2 islands. The signal takes 3 units of time, or 5 after blocking the left route. Counting islands starts a new traversal for each previously unvisited component. Nearest-source distance starts every source at distance 0, so the first time BFS reaches a target gives its shortest distance.

</details>

## Choose a chapter

Set aside 30–45 minutes per group. Write a basic solution or sketch a minimal design, then change one condition and try again. Check your result against the chapter exercises. Read the linked notes when you need to review a concept.

| Chapter | What you can practice |
| --- | --- |
| [01 · Algorithms and Data Structures](01-algorithms.md) | Choose between graph traversal, windows, heaps, DP, and other structures. Explain which change would invalidate your solution. |
| [02 · ML Foundations and Numerical Practice](02-ml-foundations.md) | Verify statistics and vectorized code on small arrays. Diagnose ML problems using data, metrics, and failure cases. |
| [03 · Transformers, Inference, and Post-Training](03-transformers.md) | Implement attention, verify masks and KV caching, and work through low-rank adaptation and within-group reward normalization. |
| [04 · ML System Design](04-ml-systems.md) | Start with goals and metrics, then design a retrieval, ranking, or generation system. Estimate scale and define fallbacks and evaluation. |
| [05 · Projects, Papers, and Interview Practice](05-interview-practice.md) | Use evidence from your own work to explain your contributions and research decisions. Practice behavioral questions and assessment formats. |

- **MLE.** Implement a numerical exercise from Chapter 02, do a design exercise from Chapter 04, and rehearse a real project with Chapter 05. Add Chapter 03 for LLM roles and Chapter 01 if your invitation includes a general coding round.
- **RS / Applied Scientist.** Start with statistics and experiments in Chapter 02. Prepare a paper or your own research with Chapter 05, then implement a relevant model component from Chapter 03. Use Chapter 04 to practice defining goals and validating results for applied or ranking roles.
- **Interview coming up.** Choose one core exercise per round listed in your invitation. Write down where you get stuck, then revisit those points from memory. [Company guides](../README.md)

## Cross-company exercise · Retrieval to ranking

Combine [Apple search retrieval and ranking](../apple/12-app-store-search.md), [TikTok dynamic candidate counts](../tiktok/09-dynamic-k-retrieval.md), and [Amazon ranking experiments](../amazon/16-search-ranking-experimentation.md).

1. The retriever returns `a, b, c, d`, in that order. The full ranker's top two are `d, b`. If you pass 2 candidates or 4 candidates, how many of those top two survive, and how many candidates does the ranker score?
2. Suppose most requests only need 2 candidates. Propose a testable rule for spending the budget on 4 candidates. Give one request where your rule could fail and explain how to use the full ranker to evaluate it.
3. Pick one quality metric and one cost metric for rollout. State what result would stop you from expanding experiment traffic.

<details>
<summary>Check your results</summary>

Passing 2 candidates keeps `b` for a retention rate of `1/2` and costs 2 scores. Passing 4 keeps both `b` and `d` for `2/2` and costs 4 scores. On held-out requests, use the same ranker on the full candidate pool to get the reference top two. Compare reference top-2 coverage and candidate scoring counts by request type. Use a small online experiment to check quality and p95 latency. Check requests your rule might miss, such as an ambiguous query with a high retrieval score near the top but the best result near the bottom. Set the minimum acceptable coverage and latency budget before experimenting.

</details>

Scale the hand-worked example to 500 test requests and inspect what the adaptive budget misses. [Run the retrieval budget lab](../../labs/retrieval-budget.ipynb)

## Track what you can do from memory

Keep one line per session with **the clue → your approach and assumptions → what happened when the problem changed → what to retest**. For example, “Unit edge weights → BFS → unequal edge weights can break shortest paths → next time, explain when to use Dijkstra's algorithm.” Move on once you can solve the base problem from memory, pass edge cases, and explain how to adapt the solution for one variation. If you've only read a problem, retest it the next day.
