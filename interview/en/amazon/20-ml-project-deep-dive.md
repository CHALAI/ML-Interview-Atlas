# Amazon Interview Prep · 20 Applied Scientist / MLE Project Deep Dive

[Related practice and self-checks](../study/05-interview-practice.md#1-practice-a-project-deep-dive-from-a-one-page-brief)

**Project deep-dive preparation · RS / MLE · Phone screens, onsite deep dives, and research interviews.** One interview account is dated September 16, 2026. Prepare a project you can explain from the original problem through experiment or deployment results. Prepare a sentence about your PhD research area as well. Amazon's Applied Scientist prep guide lists technical breadth and depth, technical presentations, and behavioral interviews among its assessment areas. [Amazon · Applied Scientist Interview Prep](https://atoz.amazon/en-us/jobs/hiring-process/interview-prep/applied-scientist)

## One-Page Project Outline

| What to prepare | Evidence to bring |
| --- | --- |
| Problem and hypothesis | The user or research task, inputs and outputs, where the old method usually failed, and what observation would overturn your hypothesis |
| Individual contribution | Which hypothesis you proposed, what you implemented, which comparison you designed, and which release or decision you owned. Identify upstream inputs, teammates' work, and who took over downstream |
| Technical path | A diagram linking data, labels, training objective, evaluation, and the actual deployment or reproduction entry point. Circle the module you owned and explain its inputs, outputs, and failure handling |
| Design trade-off | Where the baseline and one feasible alternative each ran into constraints. Record the data versions, splits, training budgets, and evaluation definitions used in a real comparison |
| Effect and scale | Metric baseline, outcome, denominator, observation window, and data source. Include scale figures relevant to your decision, such as record count, peak load, compute budget, or serving footprint. Label measured values and estimates |
| Failure and limits | The first anomaly, most plausible hypothesis, alternative you ruled out, final change, and verification. Keep one unresolved slice or limitation ready to discuss |

Draft a four-sentence PhD introduction. “I study [problem]. Existing methods struggle under [specific condition]. I was responsible for testing [hypothesis], using [experiment] to distinguish two explanations. The results support [conclusion] within [tested scope].” Let the interviewer choose whether to dig into the data, method, or a failure case.

## Three-Minute Talk and Follow-Up Sequence

- **0:00–0:30 · State the problem.** Explain who was affected, where the old approach failed, and which metric tracks improvement.
- **0:30–1:15 · Draw the data and model.** Mark where labels came from, how you split training and evaluation, and why you chose the objective. When you mention integration or launch, identify where distribution shift could occur.
- **1:15–2:15 · Explain a decision you made.** Describe your choice, the constraints, and the comparison you used. If asked about code, give a real function boundary or data contract, then trace a concrete input through it.
- **2:15–3:00 · Report the results.** State the measurement window, usage scale, and failure slices. With offline experiments alone, report offline results and identify the online evidence you still need. For a before-and-after comparison, explain how concurrent changes affect attribution.

## Practice Follow-Ups on a Failure

Explain the observation, two possible explanations, a check that distinguishes them, and the evidence that the fix worked. As a practice case, suppose top-k hit rate drops in the final search results. Weak candidate retrieval and a ranker that pushes down relevant items can cause the same symptom. Given candidate logs or an index you can replay, use a fixed query set. First check whether the target entered the candidate set, then check its rank after reranking. Use the same sequence for your own project, with the samples, logs, and verification results you actually used.

**Check the strength of the claim.** Write one impact statement or conclusion you plan to make. Beside it, record the evidence source, comparison conditions, and scope. For “the new representation improved retrieval accuracy,” specify the query set, candidate set, and definition of Recall@k. If training data and model both changed, report their combined result and propose an ablation that changes one factor at a time. If asked where you contributed, point to the step you designed, implemented, or evaluated.

**Rehearsal.** Spend 20 minutes filling in the outline and record one three-minute talk. Spend another 15 minutes on two questions. “Which variables changed in the comparison?” and “What evidence would overturn your current conclusion?” Compress each answer into one conclusion and one piece of evidence. For a Dive Deep or Deliver Results follow-up, you can use a different decision from the same project as a STAR exercise. [19 · Leadership Principles Behavioral Interviews](19-leadership-principles-behavioral.md)
