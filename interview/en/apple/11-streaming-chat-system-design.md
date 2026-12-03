# Apple Interview Prep · 11 Streaming Chat System Design

[Related practice and self-checks](../study/04-ml-systems.md#4-answer-from-evidence-and-handle-incomplete-results)

**MLE · phone screen / onsite system design.** A single candidate report dated 2026-05-26 also describes a similar question in an SWE round. The exercise is to design a conversational assistant that streams replies and preserves conversations across devices.

## Requirements and performance targets

Users can create conversations, send messages, see replies as they are generated, stop generation, and reopen their history. Start by asking about peak traffic, input and output token distributions, the model and context length, and whether clients must resume after disconnecting. For a whiteboard estimate, assume a **peak of 30 new requests per second and an average output of 500 tokens**. Set a p95 target of 1.5 seconds for time to first token (TTFT). Also measure inter-token latency (ITL), which affects how smoothly the response appears as users read.

## From user message to streamed reply

1. **Accept the request.** `POST /conversations/{id}/turns` checks conversation access and the idempotency key. It writes the user message, reply ID, generation job, and outbox record in one transaction, then publishes to the queue asynchronously. The initial design allows one active generation per conversation. A retry with the same request contents returns the existing reply ID. Reusing an idempotency key with different contents returns a conflict.
2. **Assemble context.** Use the model's tokenizer and context window to reserve output tokens, then add the system instructions, recent turns, and any earlier summaries needed. When specific facts from far back in the conversation matter, retrieve the original messages and keep their source IDs. Store historical messages in a database so clients can page through them. Give the model only the context that fits the current budget. Summaries are versioned derived data. Delete them when their source conversation is deleted.
3. **Generate on the GPU.** The router chooses a model and replica. Prefill processes the full prompt and builds the KV cache. Decode reuses cached keys and values to generate new tokens incrementally. Use continuous batching at iteration boundaries so finished requests leave promptly and new ones can join. When long inputs slow down short requests, use chunked prefill, input length limits, and a scheduling budget to bound tail latency. Allocate KV cache in blocks to reduce fragmentation. [Orca · Iteration-level scheduling](https://www.usenix.org/conference/osdi22/presentation/yu) · [PagedAttention](https://arxiv.org/abs/2309.06180)
4. **Stream to the client.** The GPU service appends text deltas to an event buffer. The gateway forwards them to clients over SSE. An event contains a reply ID, an increasing sequence number, and a type of `delta`, `done`, or `error`. Combine several tokens into one text chunk to reduce transmission overhead. Clients append and deduplicate chunks by sequence number. On reconnect, a client sends `Last-Event-ID` and the server replays missed events. If those events have aged out, return a persisted reply snapshot, then resume from its sequence number. Bound buffers for slow clients and notify the scheduler to free KV memory on explicit cancellation. [WHATWG · Server-sent events](https://html.spec.whatwg.org/multipage/server-sent-events.html)

**Failure handling.** The server persists batches of text deltas and their latest sequence number before pushing them, so text already displayed can be replayed. On completion, persist the final text and terminal status together, then send `done`. After a client disconnects, the job can keep running for a short grace period. A network reconnect only replays events. If the GPU fails after emitting some text, mark the reply as interrupted and retain what was generated. A user retry creates a new reply version so text from a second generation run cannot be appended to the old reply.

**Follow-up · Who can write after duplicate delivery or cancellation?** Grant execution rights to the generation job using a version, and deduplicate by `(reply_id, seq)`. Check the execution version and job status before committing a chunk. The cancellation transaction and the terminal state update compete for the same job record, and the first committed terminal state determines what the client sees. If cancellation commits before chunk 41 is persisted, a worker still generating cannot persist or push that chunk.

## Whiteboard estimates and production monitoring

| Quantity | Calculation or measurement |
| --- | --- |
| Decode throughput | Peak `30 × 500 = 15,000 tokens/s`. Load-test each replica with realistic input length, output length, and concurrency to find the throughput it can sustain within the latency target. Size the replica fleet with headroom for prefill and failures |
| KV memory per request | `2 × layers × KV heads × dimensions per head × cached tokens × bytes per element`. With 32 layers, 8 KV heads, 128 dimensions per head, and FP16, each cached token takes 128 KiB. For 4,096 tokens, that is about 512 MiB. For 32 such requests, KV memory takes about 16 GiB, plus model weights, temporary tensors, and allocation overhead |
| First-token or decode latency | Break TTFT down into authorization, queueing, context assembly, prefill, and delivery of the first chunk. Investigate ITL by examining decode scheduling, GPU load, and transport buffering. Track p95 separately for short and long contexts, along with cancellation rate, successful replay on reconnect, KV utilization, and queue depth |

**Self-check.** The user loses connectivity after receiving chunk 40, and the GPU has generated chunk 60. Explain how you authorize the reconnect and resume delivery at chunk 41, and how a second device can open the same persisted reply. Then explain what the UI displays if the GPU fails immediately after chunk 60 and when the user can retry.

See the previous note, [10 · RAG Chatbot System Design](10-rag-chatbot-system-design.md).
