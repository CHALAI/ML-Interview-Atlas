# ML System Design

[Study guide](README.md) · [简体中文](../../study/04-ml-systems.md)

Use the same library for all four steps. Start by helping readers find a book, then recommend what to read next, process a large batch of new catalog data, and build an assistant that answers borrowing questions. Work through each core note and the transfer exercise first. Use the extensions to revisit a difficult step in a different setting.

Start each session with a blank page. Write down what the user wants to do, the simplest viable solution, how to measure it, and one way it can fail. Draw where the data comes from, what happens to it, and where the result goes. After the exercise, mark the observation you would use to improve the design.

## 1. Turn a vague request into a measurable search task

1. **Core.** [Amazon · Science Application and Ambiguous Problems](../amazon/25-science-application-ambiguous-problem.md). Turn “make books easier to find” into a measurable goal. Define the user, what counts as success, the current baseline, and what you can change.
2. **Core.** [Apple · Apple News Search](../apple/14-apple-news-search-no-ml.md). Draw an inverted index and show how lexical retrieval and field weights can support title matches, topic queries, and index updates.

**Transfer exercise.** Design a lexical baseline for the query “intro to Python programming.” Suppose the top three results have human relevance judgments `[0, 1, 0]`, where `1` means relevant. Calculate this query's contribution to MRR@3, then write a test for availability filtering. Say what happens when a user enters an exact title.

<details>
<summary>Check your work</summary>

The first relevant result is second, so the query contributes `1/2` to MRR@3. Assess relevance and availability separately. An exact match that is checked out can still appear in general search. With “available only” selected, it must disappear. Exact known-title queries can prioritize an exact title field match. Evaluate known-title and topical queries separately.

</details>

## 2. Retrieve, rank, and measure user benefit

1. **Core.** [Google · Watch-next Recommendations](../google/16-ml-system-design.md). Sketch the inputs and outputs for retrieval and ranking. Explain what each stage learns and why the candidate pool shrinks between them.
2. **Core.** [Amazon · Search Ranking and Online Experimentation](../amazon/16-search-ranking-experimentation.md). Use the same labeled queries to evaluate retrieval and ranking separately. Define an online metric, randomization unit, and guardrails.
3. **Extension.** [Apple · App Store Search](../apple/12-app-store-search.md). Switch to queries with explicit brand intent and check exact matches, cold start, and index freshness.
4. **Extension.** [Amazon · Music Recommendations and CTR Modeling](../amazon/23-music-recommendation-ctr.md). Define impression and click labels, an attribution window, and what a “2% CTR lift” means.
5. **Extension.** [TikTok · Dynamic Candidate Budget](../tiktok/09-dynamic-k-retrieval.md). Fix a large candidate pool and a ranker, then estimate how many reference results each candidate budget misses.

**Transfer exercise.** The same ranker and a large reference pool yield a reference top five of `{A, B, C, D, E}` for a book recommendation. A small budget retrieves `{A, B, C, X, Y}`, and a large budget retrieves all five reference items. Calculate the coverage of each budget. If the large budget misses the end-to-end latency target in a load test, propose a testable rollout and one reason to pause it.

<details>
<summary>Check your work</summary>

Coverage is `3/5 = 60%` and `5/5 = 100%`. `D` and `E` are missing from the small pool, so the ranker cannot recover them. One approach defaults to the small budget and retrieves more for low-confidence requests when capacity permits. Set a hard cap and a timeout fallback. Use qualifying loans per assigned user as the primary online metric, with p95 latency and the no-result rate as guardrails. If limited inventory causes interference between experiment arms, identify the sharing boundary and consider assigning regions with separate inventory. Pause the ramp when the preset latency guardrail is breached.

</details>

## 3. Process batches, budget throughput, and recover after failure

1. **Core.** [Apple · Large-Scale Media Migration](../apple/09-media-transfer-to-ml-compute.md). Estimate effective throughput and elapsed time, then draw the transfer, verification, and shared-storage stages.
2. **Core.** [Amazon · Distributed Training Data Pipeline](../amazon/17-distributed-training-data-pipeline.md). Use an immutable input manifest, deterministic shards, and a retry-safe commit step to make reruns reproducible.
3. **Extension.** [TikTok · Content Moderation System Design](../tiktok/07-content-moderation-system-design.md). Add a real-time path for the same data. Budget separately for live deadlines, the review queue, and historical replays.

**Transfer exercise.** The library has a backlog of six million records to index. One worker pool sustains 2,000 records per second. Calculate the time to clear it and the minimum throughput for a 30-minute deadline. Then describe what should happen if a worker commits a result and exits before acknowledging the queue message.

<details>
<summary>Check your work</summary>

With one pass and no new records, the backlog takes `6,000,000 / 2,000 = 3,000 seconds`, or 50 minutes. A 30-minute deadline requires about 3,334 records per second. Allow headroom for retries and fluctuations. Use the record ID, input version, and stage configuration as the unique job key. A retry finds the committed result, and the downstream consumer deduplicates by the same result ID. Also test that a late job for an older version leaves the active index on the newer version.

</details>

## 4. Answer from evidence and handle incomplete results

1. **Core.** [Apple · RAG Chatbot System Design](../apple/10-rag-chatbot-system-design.md). Draw separate paths for offline indexing and online evidence retrieval. Evaluate retrieval and whether the evidence supports the answer separately.
2. **Core.** [TikTok · Agent Tool Use System Design](../tiktok/08-agent-tool-use-system-design.md). Change the task so the assistant must find the catalog version before looking up lending rules. Mark which calls can run in parallel, where to checkpoint, and when to stop.
3. **Extension.** [Apple · Grounded Siri Responses](../apple/15-siri-grounded-response.md). Use a sentence or two of spoken language to report the facts you verified and the information you could not confirm.
4. **Extension.** [Apple · Streaming Chat System Design](../apple/11-streaming-chat-system-design.md). Add message persistence, reconnection, and a first-output latency target to the same answer flow.

**Transfer exercise.** A user asks, “Does the Central branch have *Intro to Python*, and can I borrow it on my card?” The catalog confirms that the branch has a copy. The membership eligibility call times out. Write a spoken response, then list the state to read on recovery and two acceptance assertions.

<details>
<summary>Check your work</summary>

One answer is “The Central branch has a copy right now. I couldn't verify whether your card can borrow it.” The checkpoint should contain the verified catalog result, version, timestamp, source, and remaining call budget. Before retrying, recheck permissions and use freshness to decide whether to reuse the catalog result. Assert that a persistent membership lookup failure produces no borrowing claim. After successful recovery, assert that the answer cites only authorized results from consistent versions. For streaming, also check that reconnecting does not duplicate a span already shown.

</details>

**Readiness check.** Take three minutes to draw the search, ranking, ingestion, and answering paths for the same system. Ask someone to change one constraint, such as halving the recommendation latency budget, adding a data backlog, or making a tool time out. Point to the first step you would change, describe how you would verify it, and name the signal that would trigger a fallback.
