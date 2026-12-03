# Amazon Interview Prep · 25 Science Application Open-Ended Questions

[Related practice and self-checks](../study/04-ml-systems.md#1-turn-a-vague-request-into-a-measurable-search-task)

**Open-ended problem practice · RS / MLE · Onsite research discussion.** An interview account dated April 29, 2026, mentions a Science Application discussion. Turn a one-sentence business request into a testable goal and explain why you chose it. The official prep page also emphasizes modeling assumptions, experimentation, and scalable implementations. [Amazon · Applied Scientist Interview Prep](https://atoz.amazon/en-us/jobs/hiring-process/interview-prep/applied-scientist)

## Open with Five Clarifying Questions

1. **Customer and action.** Who has the problem and who will act on the result? Can we change product pages, rankings, or operations, or can we only make recommendations?
2. **Scope and baseline.** Which users, categories, and regions are affected? How is the current metric calculated and where is the problem concentrated?
3. **Benefit and cost.** What improvement would justify a launch? Who bears the cost of false positives and what harm do false negatives cause customers?
4. **Data and feedback.** What data is available at decision time? When can we confirm the outcome, and whose experiences or which cases are missing from the labels?
5. **Constraints and launch criteria.** When is a decision due? How much traffic, labeling budget, and deployment access do we have? What guardrail would pause the rollout?

Restate the goal and the remaining assumption in one sentence. Then cover **customer → success criteria → falsifiable hypotheses → smallest useful test → launch criteria**. If a key fact is missing, name the log or interview you would use to find it.

## Worked Exercise · Reduce Apparel Returns

Assume we can change product detail pages. Start the pilot in an apparel category with complete sizing information and enough traffic. Track returns initiated within 30 days of delivery, using the actual business policy to set the window.

| Hypothesis | Fastest way to distinguish it |
| --- | --- |
| Customers misread the sizing guide and buy clothes that fit poorly | Sample size charts and return notes. Within the same style, compare sizing questions, purchases of multiple sizes, and fit-related returns on mature orders to see whether a sizing prompt is worth testing |
| Product pages set the wrong expectations about fabric or cut | Manually compare product pages, product details, and return reasons. Check whether issues cluster around styles with discrepancies in their descriptions |
| Most losses come from wrong items or shipping damage | Join picking, warehouse, and fulfillment records to refund reasons. Check whether anomalies track the warehouse, batch, or shipping route |

**Start with a small experiment.** Use the table to prioritize the hypotheses. If sizing has the strongest evidence, keep the existing chart for control and add a prompt based on a reviewed chart for treatment. Randomize users when they first reach a pilot page and keep their assignments stable. Test this change before deciding whether a personalized sizing model is worth training. If the data points to fulfillment, work with operations to investigate batches and test process changes.

**Primary metric and guardrails.** Count fit-related returned items per 1,000 eligible users. Include only purchases made within the predefined purchase window and returns initiated within 30 days of delivery. Estimate the effect by original randomized assignment, with nonbuyers included in the denominator. Track fit-related returns per 100 delivered items to see whether the purchase mix changed. Use conversion among eligible users during the purchase window and total returns per 1,000 eligible users as guardrails. Check both by category and for new and returning users. A decline in purchases can itself reduce returns per 1,000 users.

**Practice interpreting the result.** Each arm has 1,000 eligible users. Assume each buyer orders and receives one item. Control has 120 buyers and 24 fit-related returns. Treatment has 90 buyers and 18 fit-related returns. Returns per 1,000 users fall 25%, the fit-related return rate among delivered items stays at 20%, and conversion falls 3 percentage points. Check the conversion guardrail before considering rollout, then investigate whether the prompt caused users to leave before choosing a size.

**Wait for labels to mature.** Lock cohorts by enrollment date in advance. Wait until the purchase and return windows have closed, and report undelivered orders, cancellations, and missing return reasons. Early on, check whether the prompt rendered and whether conversion is behaving unexpectedly. At the end, report the effect and confidence interval. Use prespecified benefit and guardrail thresholds to decide whether to expand, collect more data, or roll back. [16 · Search Ranking and Online Experimentation](16-search-ranking-experimentation.md)

## Pick Metrics for Other Scenarios

- **Search ranking.** Use NDCG@k for several graded results and MRR for the first correct result. Online, pair CTR with task completion or conversion. Latency can be a guardrail.
- **Rare-event classification.** Use PR-AUC to examine ranking quality. Set precision@k or precision at a fixed recall according to the review budget. Check calibration before using scores for decisions.
- **Generation evaluation.** Use consistent pairwise human evaluation on a fixed task set and report win rate. Track harmful outputs and human review cost separately, with their own thresholds for high-risk slices.

**Self-check.** Ask a friend to give you only one sentence such as “improve recommendations,” “reduce returns,” or “evaluate generation quality.” Work through the five steps in ten minutes. Ask yourself which single data check or experiment you would do tomorrow and what result would change your next step. Prepare two real project stories as well. In one, clarifying the request early changed the plan. In the other, you discovered that the original aim was wrong and brought stakeholders back into agreement. [20 · Applied Scientist / MLE Project Deep Dive](20-ml-project-deep-dive.md)

Previous guide [24 · FAR Paper Reading and Technical Discussion](24-paper-read-deepseek-v3.md).
