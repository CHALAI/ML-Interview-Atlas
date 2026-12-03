# TikTok Interview Prep · 08 Agent Tool Use System Design

[Related practice and self-checks](../study/04-ml-systems.md#4-answer-from-evidence-and-handle-incomplete-results)

**RS / MLE · Hard.** The source notes list one ByteDance AML (Volcano Engine) report, dated March 20, 2026, covering onsite system design and research rounds. The example uses a read-only assistant that can consult authorized company documents and a release catalog.

**Design exercise.** The assistant needs to chain several lookups for a single request and return an answer with verifiable sources. Establish user permissions, how current the evidence must be, and the latency budget before choosing how to retrieve tools, save checkpoints, and handle partial failures. Use the release catalog as the practice scenario.

## Two-minute whiteboard walkthrough

1. **Plan.** Specify the deliverable and a verifiable completion criterion. To answer “What is the current mobile release, and what are its known limitations?” the assistant identifies the platform and release channel, then finds the version record and documentation for that version.
2. **Select tools.** Determine which tools are authorized for the user's identity, tenant, and task scope. Narrow the catalog by task category, then use keyword and vector search to select a short list. Include those tools' purposes, parameter schemas, and response contracts in context. Before execution, check resource permissions again and validate IDs, dates, ranges, and cross-field constraints. Identifiers such as `release_id` come from verified query results.
3. **Execute and update.** Run steps in dependency order. For example, query the release catalog for a `release_id`, then use that version to fetch the release notes and known limitations in parallel. Validate tool responses before adding them to the fact table. Record a source reference, observation time, and version for each fact.
4. **Finish.** Have the runtime check the completion criteria, step count, deadline, and call budget. When the evidence is complete, return a cited answer. If only part of the evidence is available, state what is missing. If the platform is ambiguous, access is denied, or a failure persists, clarify the request, return a partial result where possible, or hand it off to a person. [ReAct reasoning and tool interaction](https://arxiv.org/abs/2210.03629) · [MCP tool definitions and calls](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)

## Request context and persisted state

| Where | What to store |
| --- | --- |
| Model context | The current objective, outstanding steps, summaries of the most recent calls, and the verified facts and tool schemas needed for the current step |
| Persisted task state | The `task_id`, stage, `revision`, completed steps, call status, evidence IDs, and remaining budgets. Save checkpoints and use them to recover after a restart |
| Long-term memory and audit | Store explicitly authorized, reusable preferences with their provenance, scope, and expiration. Retrieve the entries needed for the current task and recheck access. In a separate tool audit log, save call IDs, tool versions, result status, and elapsed time. Redact parameters and results as needed |

When parallel tasks return, conditionally update state using the expected `revision`. On a revision conflict, reread the state and merge independent results by step ID. Let the scheduler decide how to handle stale results. After recovery, reuse the same logical call ID to avoid processing a result that was already recorded. Run steps in parallel only when they are independent. If you start a potentially useful call early, limit speculative execution to low-cost, read-only tools with clearly scoped authorization. Cancel speculative calls if they time out or become unnecessary. Key cached results by the user's permission scope, normalized parameters, tool, and data version. Recheck freshness and permissions on reads. [LangGraph state persistence](https://docs.langchain.com/oss/python/langgraph/persistence)

## Failure handling

| Failure | System behavior |
| --- | --- |
| Wrong parameter type or entity ID | Block the call and return a structured field error. If the entity does not exist, check the available evidence or ask the user to confirm. Limit correction attempts |
| Missing fields, malformed output, or wrong version | Validate against the output schema and business constraints. Record invalid data as an error, try another authorized source if available, or leave the corresponding evidence gap |
| Tool timeouts, replay, and side effects | Use bounded backoff for retryable read-only failures. If adding write tools, require separate write permissions and confirmation, and use idempotency keys the downstream service recognizes. After a timeout, check the outcome first. If it cannot be confirmed, stop for human verification |
| Tool loops | Compare normalized tool names and arguments along with progress in the task state. Stop repeated calls that make no progress. Set a polling interval and deadline for legitimate polling |

## Four levels of evaluation

- **Call-level regressions.** Check that the correct tool appears among the candidates, parameters are valid, permissions stay enforced, and errors are correctly classified and handled. Inject timeouts, schema errors, revoked permissions, and duplicate responses.
- **Trajectory and task evaluation.** Replay against a fixed version of the tool data. Test that step dependencies are respected, recovery works, and execution terminates within budget. Check the final answer and citations end to end. Allow multiple valid paths to complete a task and assess the outcome and required constraints.
- **Human review.** Sample low-confidence traces, long call chains, traces with frequent fallbacks, and traces with disputed tool choices. Randomly review some successful traces as well to collect additional hard cases.
- **Online experiments.** Split traffic by user or session. Track verifiable task completion, correction and handoff rates, call counts, cost, error rate, and p95 latency. Log catalog, model, and data versions so differences can be replayed.

**Practice.** You have the version from the release catalog. The release notes lookup succeeded, and the known limitations page timed out. Explain what evidence the checkpoint contains, which step needs to be retried after a restart, and how the final answer can report the verified version and notes while flagging the missing limitations.

Now suppose the release catalog changes before recovery. If the user asked for the current release, verify the version again, retain the old release notes in the audit log, and gather evidence for the new version. If the user explicitly asked about the original release, continue with its fixed version ID. Track version consistency and tool-call success separately in evaluation.

Previous problem [07 · Content Moderation System Design](07-content-moderation-system-design.md).
