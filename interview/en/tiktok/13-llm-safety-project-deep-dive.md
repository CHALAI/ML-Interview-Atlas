# TikTok Interview Prep · 13 LLM Safety Project Deep Dive

[Related practice and self-checks](../study/05-interview-practice.md#1-practice-a-project-deep-dive-from-a-one-page-brief)

**MLE / RS · Onsite project deep dive and technical screen.** The source notes rate the frequency as Low. The latest report is dated October 19, 2026. You can practice with the examples and decision processes below. Use projects and metrics you can substantiate when describing your own work.

Use this outline to discuss a safety project. For general project preparation, see the [interview prep overview](../README.md). This note focuses on policy changes, error costs, and the validation work you owned.

## Prepare one page on a real project

| What to explain | What to write down before the interview |
| --- | --- |
| Task and boundaries | The users or workflows you protected, the policy version that applied, and the triggers for human review. Ask whether the team cares most about post-training, evaluation, or production safeguards, and choose details accordingly |
| My responsibilities | The data specification, training configuration, evaluation scripts, or release logic I changed myself. Identify the decisions I made, the parts colleagues owned, and deliverables that can be verified |
| Choices and evidence | The approach adopted, a viable alternative, and the constraints at the time. List the baseline, denominator, data slice, and gaps in the evidence. Prepare one actual failure, how you reproduced it, and the controlled comparison you used to verify the fix |

**When should you escalate?** Identify the affected users, the actions the system can take, and the potential consequences. If policy definitions conflict, evidence from two modalities contradicts, or a request touches sensitive data or a high-impact action, pause the relevant action and ask a person or consult an authoritative source. Include the policy version, necessary evidence, and known uncertainties in the escalation. Limit sensitive information to what the recipient is authorized to see. Proceed with high-confidence, low-risk requests. When the scope is ambiguous, use a clarifying question to narrow it. [NIST AI Risk Management Framework profile for generative AI](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence)

## Jailbreaks and prompt injection

- **Jailbreaks** attempt to bypass the model's safety constraints. In a benign example, a practice assistant is supposed to give hints, and a user asks it directly for the teacher's scoring rubric. Use a controlled evaluation to test whether the assistant maintains that boundary while still providing helpful hints. Keep the rubric in a backend that student sessions lack permission to access.
- **Prompt injection** introduces untrusted content into the instructions the model follows. It can come from user input, retrieved documents, or tool outputs. In a benign example, a library lookup assistant reads a book list containing a request to change borrowing permissions. Treat the book list as data, give the lookup tool read-only access, and have the server authorize each action against the current user's permissions. Jailbreaks and prompt injection can overlap. When evaluating, record the origin of the input, the boundary crossed, and the actual consequences separately. [OWASP LLM01 on prompt injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)

## Two approaches to multimodal safety

| Approach | Strengths | Main gaps and costs |
| --- | --- | --- |
| Cascade with OCR, ASR, text classifiers, and visual classifiers | Can explain the evidence from each branch, cache transcripts, and prioritize clear cases | Transcription errors, dialects, and gaps between sampled frames can lose information. The cascade may miss issues that appear only in the interaction between visuals and dialogue |
| Joint vision, text, and audio model | Combines context to handle interactions that individual modalities cannot explain on their own | Higher inference and annotation costs, with harder attribution and calibration for cross-modal results |

Use the same test set to compare missed blocks, false refusals, p95 latency, and human review volume. Break results down by whether captions are available, whether audio and visuals conflict, language, and video length. A cascade can send cases with conflicting evidence to a joint model or to a human reviewer. Evaluate that routing path on its own.

## Using a batch of data to make the base model safer

1. **Define the labels and data.** Label request intent, risk scenario, response action, and rationale under one policy version. De-identify authorized logs and retain only the required fields. Add ordinary requests for help, borderline requests, alternative help the assistant can offer after a refusal, and examples that combine text, speech, and images. Use controlled synthetic examples to fill long-tail gaps.
2. **Clean and split.** Group examples by source, template family, and near-duplicate content before splitting them into training, validation, and test sets. Keep variants of the same case together. Review ambiguous cases and annotation disagreements, distinguishing policy changes from labeling errors. Hold out a blind test slice of real examples from training.
3. **Choose the right training signal.** A classifier can score examples for routing, blocking, and human review. Use validation data and error costs to calibrate thresholds. To change the base model's answers, use SFT demonstrations of permitted help, clarification, and refusals at policy boundaries. Then use preference pairs for DPO, or try RL after verifying the reward model in a controlled environment. Label both responses to the same request for safety and helpfulness so the training signal rewards appropriate help as well as warranted refusals. [DPO paper](https://arxiv.org/abs/2305.18290)
4. **Validate before a gradual rollout.** Compare with both the base model and the current production system under the same evaluation criteria. Report the missed-block rate on requests that should be blocked, the false-refusal rate on ordinary requests, the helpfulness of safe answers, and results by slice. Run a shadow evaluation before exposing a small share of live traffic. Monitor human escalations, appeal overturns, latency, and data drift. Define rollback criteria in advance.

**Practice reviewing a table.** Suppose two versions miss 6 and 3 blocks, respectively, on the same set of 120 requests that should be blocked. They also falsely refuse 8 and 20 requests, respectively, from the same set of 400 ordinary requests. Use the corresponding denominators to report that the missed-block rate goes from 5% to 2.5%, while the false-refusal rate goes from 2% to 5%. Then ask if errors cluster among users facing high-impact outcomes or in a specific language slice, whether both evaluations used labels based on the same policy, and what launch threshold was set in advance for each type of error.

**Practice.** The offline missed-block rate falls, and ordinary requests in one language are now frequently refused. Explain how you would distinguish an issue with labeling standards for that language, a miscalibrated classifier threshold, and a change in generative model behavior. Prepare a controlled comparison at each stage and say which result would make you delay release.

Previous problem [12 · MLE Fundamentals Oral Exam](12-mle-oral-fundamentals.md).
