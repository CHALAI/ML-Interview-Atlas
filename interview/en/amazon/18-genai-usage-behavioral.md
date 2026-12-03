# Amazon Interview Prep · 18 GenAI Use and Lessons from Failure

[Related practice and self-checks](../study/05-interview-practice.md#3-turn-the-same-project-into-a-behavioral-story)

**Behavioral interview prep · Phone screen, on-site, and final round.** An interview report dated 2026-09-13 mentions GenAI use and reflecting on the experience. Prepare three examples from your own work that answer how you used GenAI, what went wrong, and why you chose your approach. Give a clear 90-second STAR answer, then be ready to elaborate on your own judgment, verification, and next steps.

## Three STAR Stories

### 1. Success · Improving a Specific Task

- **S / T** — Who used to handle `[task]`? Each occurrence took `[time]`. What consumed the most time? I was responsible for improving `[step]` while maintaining `[acceptance criteria]`.
- **A** — Give an example of a decision you made. For example, have the model extract recurring needs from interviews into a fixed set of fields with references to the source passages, then use labeled examples to adjust the prompt and decide what to review.
- **R** — Compare total time across similar tasks. Include fact-checking, retries, and manual edits. Report `[sample size]`, `[time before and after]`, `[acceptance pass rate]`, and who adopted the workflow in practice.

**Follow-up.** Why did you choose this step? Which result would you most need to retest in another department or with longer inputs?

**How do you show the change caused the time savings?** Select tasks of similar difficulty from a project you worked on. Compare the original workflow and the assisted workflow under the same acceptance criteria. If one person repeats a task under both conditions, alternate which workflow goes first to reduce familiarity bias. Count rework and human verification in the total time. If the comparison also involved narrowing the scope of acceptance in the old workflow, explain that the measured difference reflects the combined workflow changes. Describe how you could measure the model's contribution separately.

### 2. Failure · Finding and Fixing a Problem

- **S / T** — Pick an error that actually occurred and record the input, the model output, and the business impact. For example, a knowledge assistant cited a procedure that had expired.
- **A** — Describe the first warning sign and how you reproduced the issue with a known answer. Explain how you traced the problem to retrieval, generation, or citation verification. If the source version was the problem, add filtering by version and effective date and put the error case in the regression set. If the evidence is still insufficient, flag the result as needing verification or ask the user to confirm it.
- **R** — Explain how you contained the immediate harm and how you verified the fix. Record the affected scope, the denominator for the retest, the change in error rate, and remaining risk. If you only have offline results, state what the offline set covers.

**Follow-up.** When did you realize your original judgment was wrong? How did you tell whether the model made something up or retrieval returned an old document? Which check would you add first if you did it again?

### 3. Trade-offs · Dividing Work Among Models, Rules, and Human Review

- **S / T** — I needed to complete `[task]` within `[cost, latency, quality, or data constraints]`. The available options were `[human or rules-based baseline]` and `[available model or retrieval approach]`.
- **A** — Compare the options on the same representative tasks, reference material, and acceptance criteria. Give the model versions you actually tested, pass rates, p95 latency, cost per accepted result, and types of errors. Use deterministic rules to validate fields with stable formats. Use a model with spot checks to classify free text.
- **R** — State your final choice, what it sacrificed, and what changes in failure rate, cost, or coverage would make you switch. For a cross-team project, identify who uses the result, who helped define acceptance, and who maintains it.

**Follow-up.** If the interviewer asks how ChatGPT, Claude, or internal models you have used differ, choose a task you tested yourself. State whether you used a web product or an API and whether retrieval, tools, and system settings were consistent across the comparison.

## Technical Follow-up · Multi-Turn Assistants and Context Limits

Anchor the answer in a real scenario, such as searching internal documents for an answer and then checking the latest ticket status in a structured system.

1. **State.** Keep the task objective, user-confirmed constraints, entity IDs, and references to tool results in structured session state. Retrieve only relevant history and current evidence on each turn. When the context budget is tight, preserve essential constraints and sources, summarize earlier dialogue, and leave room for this turn's tool results and output. If important information conflicts, check the sources again.
2. **Tools.** Document retrieval returns passages and versions. The ticket tool accepts structured IDs and validates parameters. Explain when you retry, clarify, or hand control back to the user after a timeout, an empty result, or an expired source. In a multi-turn request, the assistant needs to recognize actions it has already completed.
3. **Evaluation.** Use actual failures to build test cases for long conversations, midtask changes to requirements, stale evidence, and tool failures. Measure task pass rate, citation accuracy, tool call success rate, and total time individually. Use adoption or the rate of human takeover to determine whether the workflow improved in practice.

See the previous question, [17 · Distributed Training Data Pipeline](17-distributed-training-data-pipeline.md).
