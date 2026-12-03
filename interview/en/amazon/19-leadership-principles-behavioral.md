# Amazon Interview Prep · 19 Leadership Principles Behavioral Interviews

[Related practice and self-checks](../study/05-interview-practice.md#3-turn-the-same-project-into-a-behavioral-story)

**Behavioral interview preparation · Phone screens, onsite interviews, and final rounds.** The latest entry in the notes is dated October 3, 2026. Amazon's Applied Scientist prep guide suggests using STAR to describe specific experiences and including data where applicable. A research story can start with a judgment call, an experiment, a collaboration, or a deployment outcome. [Amazon · Applied Scientist Interview Prep](https://atoz.amazon/en-us/jobs/hiring-process/interview-prep/applied-scientist)

## Story Matrix for the 16 Principles

Start with incidents from 3–5 real projects. Pick a primary story for each principle and a backup for recurring question types. The table gives ideas for finding material. One project can illustrate several principles. Choose a specific decision that fits the question. [Amazon · Leadership Principles](https://www.aboutamazon.com/about-us/leadership-principles)

| Leadership Principle | Primary story idea | Backup story idea | Evidence to bring |
| --- | --- | --- | --- |
| Customer Obsession | Worked backward from a customer failure to make a change | Explained the side effects of a customer request and adjusted the plan | Affected users, task completion, or complaint volume |
| Ownership | Took on a cross-team problem with no clear owner | Addressed a long-term maintenance risk after delivery | Scope of responsibility, who owned the follow-up, and whether the problem recurred |
| Invent and Simplify | Consolidated duplicate data or experimentation workflows | Met delivery standards with a simpler model | Steps, maintenance cost, and the quality threshold you kept |
| Are Right, A Lot | Changed your judgment after new evidence | Sought opposing views and tested a key assumption with incomplete information | Information available at the time, evidence against your view, and when you changed your mind |
| Learn and Be Curious | Learned a method to solve a practical problem | Reproduced a result and applied it to a new task | A verifiable change before and after learning |
| Hire and Develop the Best | Helped a colleague take on work independently | Designed an onboarding exercise and revised it after feedback | What the person later delivered on their own |
| Insist on the Highest Standards | Found a quality regression in one segment and delayed release | Added regression evaluation or data acceptance criteria | Scope, defect rate, and how you prevented recurrence |
| Think Big | Expanded a solution from one team to several | Reframed a research question to serve a broader need | Expansion plan, actual adoption, and constraints |
| Bias for Action | Ran a small, reversible experiment under uncertainty | Tested a key assumption first while juggling deadlines | Risk limit, stop conditions, and time to decision |
| Frugality | Iterated within a fixed compute budget | Reused existing assets to avoid duplicated work | Cost per task, latency, and a quality comparison |
| Earn Trust | Acknowledged and corrected a communication or delivery mistake | Gave or acted on specific, difficult feedback | The other person's concerns, your commitment, and what you delivered |
| Dive Deep | Found a segment-level failure while aggregate metrics looked healthy | Traced samples, logs, and data lineage to a root cause | First abnormal signal, hypotheses ruled out, and time to diagnosis |
| Have Backbone; Disagree and Commit | Raised an objection and then carried out the team's decision | Influenced teams without direct authority to adopt a risk control | Reasons for disagreeing, who made the decision, and what you did afterward |
| Deliver Results | Met acceptance criteria despite a major obstacle | Reprioritized scope and recovered after missing a milestone | Delivery date, scope trade-offs, and acceptance results |
| Strive to be Earth’s Best Employer | Reduced on-call burden while maintaining service quality | Improved participation or made reviews more accessible | Distribution of workload, changes in participation, and ongoing feedback |
| Success and Scale Bring Broad Responsibility | Identified and mitigated effects on other groups during rollout | Introduced controls for data use, privacy, or resource consumption | Scope of impact, results by group, and how constraints were enforced |

## Rehearse the Follow-Ups

- **STAR opening.** In 60–90 seconds, explain who was affected, what you owned, two actions you took, and the result. Connect team outcomes to your own decisions. Prepare one sentence on what you would verify earlier next time.
- **Measurement.** Record the baseline, denominator, observation window, and comparison group. For practice, a failure count falling from 120/1,000 to 75/1,000 means a drop from 12% to 7.5%, a decrease of 4.5 percentage points or 37.5% relative. If your evidence comes from a before-and-after comparison, explain concurrent changes and limits on attribution. Without business conversion data, use observations such as reproducibility rate, processing time, or affected sample counts.
- **Disagreement and a deadline.** State the shared goal, what you verified, and what information was still missing. Explain who made the decision, what you did afterward to mitigate the risk you raised, and what signal would make you raise the issue again.
- **Incidents and feedback.** Describe an incident in the order you detected, contained, diagnosed, fixed, and checked it for recurrence. Bring evidence for each point in time. For difficult feedback, explain what you heard first, which behavior you changed, and where you saw the effect.
- **RS / MLE follow-ups.** Start with an experiment or deployment change you led. Be ready to explain the data split, baselines and ablations, failure slices, and rollout guardrails. Keep track of the improvements measured in a paper or offline evaluation, changes observed for real users, and your specific contribution.

**Check a story with two follow-ups.** For the same failed experiment, a Dive Deep answer should name the observation that distinguished two causes. An Ownership answer should explain what you took on, how you arranged the retest, and who owned the follow-up. If both answers end with “the team solved it,” go back to the experiment configuration, code, or handoff you changed, and choose evidence you can discuss in detail.

Previous guide [18 · GenAI Use and Failure Reviews](18-genai-usage-behavioral.md).
