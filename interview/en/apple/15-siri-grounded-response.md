# Apple Interview Prep · 15 Siri Voice Responses Grounded in Tool Evidence

[Related practice and self-checks](../study/04-ml-systems.md#4-answer-from-evidence-and-handle-incomplete-results)

**MLE · Medium.** The source material lists the frequency as Low and the most recent report as 2026-03-28. The question appeared in phone and onsite system design interviews.

**Practice prompt.** Design a voice assistant that answers questions using tools. The user may leave the entity ambiguous, a tool may return incomplete or stale data, and the response must be short enough to understand when heard once. Explain when to ask for clarification, when to answer, and how to verify numbers and qualifiers before speaking.

## 10-Minute Whiteboard Walkthrough

1. **Understand the request.** After transcription, identify the intent and required fields such as person, place, or time, then select the designated tool. “Is my train delayed tonight?” requires identifying the train and date. If two tickets match, ask one question that distinguishes them.
2. **Call tools and collect evidence.** Obtain structured results from authorized tools. Retain the `evidence_id`, entity ID, field values, units or time zone, source, timestamp, and status. Handle timeouts, stale data, and conflicting sources before selecting fields relevant to the request. For live train status, use recency and source authority to select evidence. If only the scheduled time is available, give it and say that live status is unavailable.
3. **Generate and verify.** For simple questions, fill a template with verified fields. For complex ones, have the model combine facts from the same evidence set and attach the corresponding ID to each claim. Verify every claim that will be spoken, including the entity, time, numbers, units, field status, and evidence freshness. For free text, a classifier can help check attribution. Use programmatic field-by-field comparisons for required numbers and dates wherever possible. If verification fails, fall back to a template, make another query, or ask for clarification.
4. **Deliver the spoken answer.** Select the required facts before writing the sentences. Format dates, numbers, and time zones for speech. For example, aim for one or two sentences lasting about 8–12 seconds, measured using the actual TTS audio. Lead with the fact that answers the user's question most directly. Put optional details on a screen card or leave them for a follow-up. After shortening the answer, check that required fields and qualifiers such as “expected” or “scheduled only” are still present. Play the first segment containing factual claims only after it passes verification. [Google Research on evaluating spoken responses](https://research.google/blog/evaluation-of-speech-for-the-google-assistant/)

## Common Sources of Hallucinations

| Failure mode | Practical safeguard |
| --- | --- |
| The tool omits a key field | Handle missing fields, timeouts, and empty results separately. If live status is unavailable, say so and give the information you have. |
| The answer uses old memories or stale events | Use conversation history to resolve references. Fetch current status again and check timestamps and validity periods field by field. |
| Tool results are ambiguous or conflicting | Verify the entity, date, and time zone first. Ask a follow-up if the ambiguity remains, so that facts from separate records never get combined into a single claim. |
| The tool payload contains untrusted text | Keep structured evidence separate from system instructions. Extract only allowlisted fields and prevent text in tool results from triggering subsequent actions. |
| Excessive shortening or changes in formatting | Define required spoken fields for each task, such as train number, expected time, and confirmation status. Verify the shortened answer and use the time budget to prioritize qualifiers and the main answer. |

## Long Context and Evaluation

Keep the latest few turns in short-term dialogue context. Store longer-lived state such as preferences in structured, versioned fields with provenance. For older conversations, retain summaries that help interpret the request and let the system retrieve the original messages they reference. Filter large tool responses by entity, field, and time before passing relevant evidence to the generator. Generate with verified evidence from the current turn and user state that is still valid. Historical summaries can point back to the original evidence.

- **Factuality and coverage.** Annotate a fixed snapshot of tool results. At the claim level, measure the proportion supported by evidence. At the task level, measure required-field coverage, correct clarification, and correct abstention when evidence is absent. Evaluate tool correctness and response fidelity to the tool results separately.
- **Spoken usability.** Run human listening reviews and preference comparisons. Record p50 and p95 spoken duration, latency to the first useful audio, and the error rate for hearing key fields. Online, monitor user corrections, repeated queries, and abandonment. Break results down by intent and context length, and investigate the actual causes behind those signals.
- **Challenge set.** Include empty or stale results, inconsistent time zones, old facts from long conversations, untrusted tool text, and cases where shortening tends to remove qualifiers. Check whether changes preserve the core facts.

Keep the same questions and tool snapshots in the regression set. Have annotators first decide which questions are answerable, then report two metrics. **Answerable-question coverage** is the share of answerable questions that receive an answer. **Grounded answer success rate** is the share of answerable questions that receive a correct answer retaining all required fields and passing verification. For questions missing key evidence, separately measure how often the assistant correctly asks for clarification or says the information is unavailable. This distinguishes effective safeguards from overly aggressive filtering that reduces coverage.

**Self-check.** A train is scheduled to leave at 18:00. The tool estimates departure at 18:16 on the same date and in the same time zone. The platform field is missing. A valid response is “Your train is expected to be 16 minutes late and leave at 6:16 p.m.” If the tool only has the scheduled time, use “Your train is scheduled to leave at 6 p.m. Live status is unavailable right now.” Both answers can be checked field by field.

See the previous note, [14 · Apple News Search System Design Without ML](14-apple-news-search-no-ml.md).
