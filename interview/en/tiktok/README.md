# TikTok / ByteDance Interview Prep for MLEs and Research Scientists

[Study guide](../study/README.md) · [简体中文](../../tiktok/README.md)

If you’re switching from another company’s interview formats, start with the [shared interview preparation guide](../README.md).

## Overview

TikTok’s official recruiting FAQ says the process varies by role, team, and region. A typical Early Careers process includes resume screening, an online assessment where applicable, team interviews, and an offer if you pass. Your recruiting contact will confirm the assessment, rounds, and schedule for your role. The official tips include reviewing the job description, preparing relevant examples, and explaining why you want to join. [TikTok Recruiting FAQ](https://lifeattiktok.com/faq/?language=en) · [Early Careers FAQ](https://lifeattiktok.com/earlycareers/faq/?language=en) · [Official interview preparation tips](https://lifeattiktok.com/interview)

This guide draws on candidate reports from TikTok Ads / Search, recommendations, and USDS, as well as ByteDance teams including e-commerce and AML. Candidates describe online assessments (OAs), phone screens, onsite coding or design rounds, research discussions, and hiring manager interviews. Some technical screens start with a paper or resume discussion, then move to ML fundamentals and writing code by hand. The online assessment note comes from a single research scientist internship report. The exercises draw on candidate reports, and the detailed input assumptions, examples, and solutions are for practice.

## Prepare for behavioral interviews, project deep dives, and research discussions

- **Behavioral interviews and team fit.** Organize real stories about disagreements, ambiguous goals, failures, prioritization, and influence. Keep one decision you made yourself and an outcome you can verify for each story. Prepare a backup story from a project you don’t usually discuss. When speaking with a hiring manager about delivery, explain which decisions you owned. With senior leaders, start with the user problem, the investment, and the verified impact, then add technical detail in response to follow-up questions. Rehearse your opening in Chinese and English using the same facts.
- **MLE project deep dives.** Make a note card for each of two or three projects. Trace one example or request through the data, labels, features, model, loss, production behavior, and alerts. Be ready to reproduce a failure, explain which hypothesis you ruled out, and say which control experiment confirmed the cause. For results, know the baseline, denominator, observation window, and user slices. Label estimates and measurements clearly.
- **RS papers and safety projects.** Choose a contribution you can discuss in depth. Open with the question, claim, key experiment, and limitations. Prepare a credible alternative design and an experiment that holds the budget, data, and evaluation method constant. For safety projects, also cover the policy or label definitions, the costs of false blocks and missed cases, human review, and when to stop a staged rollout. Be specific about what you decided and implemented.

## Notes by interview format

### Behavioral interviews and project discussions

- [10 · Resume and Project Deep Dive](10-project-resume-deep-dive.md)
- [11 · Hiring Manager Final Round and Behavioral Interview](11-hiring-manager-final-behavioral.md)
- [13 · LLM Safety Project Deep Dive](13-llm-safety-project-deep-dive.md)

### Writing code by hand

- [01 · Self-Attention and Binary Cross-Entropy](01-self-attention-and-cross-entropy.md)
- [02 · Reverse Nodes in K-Group](02-reverse-nodes-k-group.md)
- [03 · Kth Largest Element in an Array](03-kth-largest-quickselect.md)
- [04 · Maximum Catch from Diminishing-Return Fishing Ponds](04-decaying-fishing-ponds.md)
- [06 · MinStack, MaxStack, and Streaming Median](06-stacks-and-streaming-median.md)

### Online assessment

- [05 · CodeSignal ML / RS Online Assessment](05-codesignal-ml-oa.md)

### System design

- [07 · Content Moderation System Design](07-content-moderation-system-design.md)
- [08 · Agent Tool Use System Design](08-agent-tool-use-system-design.md)
- [09 · Dynamic K from Retrieval to Ranking](09-dynamic-k-retrieval.md)

### ML fundamentals oral interview

- [12 · MLE Fundamentals Oral Interview](12-mle-oral-fundamentals.md)
