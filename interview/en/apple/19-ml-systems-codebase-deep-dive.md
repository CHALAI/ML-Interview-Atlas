# Apple Interview Prep · 19 ML Systems Codebase Deep Dive

[Related practice and self-checks](../study/05-interview-practice.md#1-practice-a-project-deep-dive-from-a-one-page-brief)

**MLE · Medium · Phone screen / technical screen.** The source notes record one report, dated 2026-07-01. The hiring manager's technical screen may focus on one project throughout. Choose a project for which you can explain the interfaces, where it writes data, and how to reproduce a failure.

Use one real request to connect your answers. Prepare a sanitized input example, the main state transitions, and the acceptance test results. Mark the interfaces you defined and the upstream and downstream components you took ownership of. Use the same diagram to show the successful path and where execution resumes when a step fails.

## One-Minute Architecture Diagram

Spend 15 seconds on the user's task and the scope you owned, 25 seconds tracing the request, and 20 seconds explaining where the data came from and how you validated the result. This example uses a **hypothetical research paper search assistant**. Substitute the interface names and storage choices from your own implementation.

- **Request flow.** FastAPI accepts a query and returns a job ID → a worker runs the workflow → the workflow retrieves, filters, and checks evidence → it saves results and citations → the client polls for status.
- **Data flow.** Paper metadata and PDFs → parsing and deduplication → section-based chunking → batch encoding → release matching versions of the corpus, index, and model. Offline evaluation uses a fixed corpus version and annotated questions.
- **Deployment flow.** Deploy the API, query workers, and indexing jobs separately. Replay the fixed evaluation set before release, then monitor quality and latency on a small fraction of live traffic. When switching indexes, switch to the matching encoder at the same time. Roll back to the previous working version if issues arise. Use one `job_id` to connect timing, candidate counts, and failure reasons across steps.

## Walk Through Three Interfaces in the Codebase

1. **Separate the API from execution.** For example, `POST /research-jobs` validates `query`, `filters`, and `top_k`, checks corpus permissions, and writes the job and the event to be published in a single transaction. It returns `202` and `job_id`. For the same caller, reuse the job if the idempotency key and request parameters match. Return a conflict if that caller reuses the key with different parameters. The worker consumes jobs from the queue. `GET /research-jobs/{id}` returns status, paper IDs, results, and citation page numbers according to the caller's permissions. Use FastAPI's response model to validate and filter returned fields. [FastAPI response model](https://fastapi.tiangolo.com/tutorial/response-model/)
2. **Define the state that each node reads and writes.** LangGraph state can include `query`, `corpus_version`, candidate IDs, evidence IDs, remaining retrieval budget, and errors. Set `thread_id` from `job_id` and persist execution checkpoints. Use deterministic rules for filtering, deduplication, authorization, and budget checks. Call the model only in nodes that need to rewrite ambiguous queries or summarize evidence. Cap retries for retrieval timeouts. If evidence is insufficient, try keyword retrieval or return an insufficient-evidence result. Nodes can run again during recovery, so use stable keys to deduplicate external writes. For example, if the result reaches the database and the worker crashes before it commits the checkpoint, replay looks up the existing result by the same `job_id`. [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) · [LangGraph durable execution](https://docs.langchain.com/oss/python/langgraph/durable-execution)
3. **Explain PDF retrieval through scoring and attribution.** Detect scanned pages during text extraction and run OCR when necessary. Split text into chunks by section, recording paper ID, version, page number, and chunk ID. Use matched retrieval encoders for documents and queries. After L2 normalization, the inner product of nonzero vectors equals cosine similarity. Exact search provides a baseline for checking the ANN index. Use keyword search for titles, authors, and DOIs, and vector retrieval for topic descriptions. Merge results, deduplicate by paper ID, and use a reranker to check the relevance of candidate chunks to the query. Return passages and page numbers that support the answer. [Faiss distances and similarity](https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances)

## Design Decisions and Failure Walkthrough

| Decision to defend | Explain the trade-off and how you tested it |
| --- | --- |
| Fixed workflow or agent | Use a fixed workflow when one retrieval pass suffices. Add branching with a step limit if the first round of evidence determines which paper to look up next. Compare task success rate, number of calls, and p95 latency. |
| What the database stores | Put raw PDFs in object storage. Use a relational database for job status, document versions, and permissions. For a small corpus with many filters, try vector search in the same database first. If throughput or index memory becomes a bottleneck, load-test a separate vector service and explain the costs of updates, revoking access, and rebuilding the index. |
| How to compare retrieval approaches | Run BM25, vector search, hybrid search, and reranking on the same questions with the same corpus version, annotations, and candidate budget. Measure evidence Recall@K, answer agreement with citations, p95 latency, and cost. Split by paper or time and separately inspect title queries, ambiguous topics, and scanned documents. |

Prepare a failure analysis from your own project. Walk through the symptom, the step with the unexpected input or output, a reproducible example, the fix, and its verification. Suppose a citation points to the right page but the wrong passage. Retrieve the original text by `chunk_id`, then determine whether the cause is misaligned chunks, an index version mismatch, or a citation assigned to the wrong passage during generation. Use the same evaluation set to check the scope of the fix.

**Follow-up on recovery.** Suppose the result has been written to the database and the worker exits before updating its checkpoint. Explain how repeated delivery identifies the same job, which steps can be recomputed and which must reuse existing results, and when the client can see the result. To test recovery, inject a failure between the two writes and rerun the job. Verify that only one final result becomes visible and that the citations still match the corpus version. Use real logs or tests from your project in place of this example.

**30-minute mock interview.** Spend the first minute on the architecture, the next 9 minutes tracing one request, 10 minutes comparing designs and evaluations, 7 minutes on a failure and how you would redesign the system, and the final 3 minutes on your questions for the interviewer. Prepare a piece of evidence for each component, such as an interface example, an actual replay, a production observation, or a reproduction script.

See the previous note, [18 · Data Center Storage Demand Forecasting](18-data-center-storage-forecasting.md).
