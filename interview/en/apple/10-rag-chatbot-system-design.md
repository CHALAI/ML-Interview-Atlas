# Apple Interview Prep · 10 RAG Chatbot System Design

[Related practice and self-checks](../study/04-ml-systems.md#4-answer-from-evidence-and-handle-incomplete-results)

**MLE.** A single candidate report dated 2026-06-10 lists this question in a phone screen and an onsite system design round (`phone-screen` · `onsite-system-design`). The onsite also had a multimodal GenAI variant.

## Design prompt and practice assumptions

Design a multi-turn assistant that answers questions about an internal knowledge base and lets users open the original sources from an answer. Start by asking where documents come from, which languages and formats they use, who can access them, how quickly updates and access revocations take effect, and what the corpus size, peak QPS, latency, and cost targets are. For the exercise, assume the first version covers the internal wiki and PDFs, with about 100,000 documents, 1 million chunks, and a peak of 50 QPS. Aim to make content updates searchable within 5 minutes and enforce access revocation as soon as the permissions directory updates. Target p95 latencies of 1.5 seconds for the first verified sentence and 4 seconds for the complete answer.

## Document ingestion and indexing

1. Connectors consume create, update, and delete events. Store source files and document versions in object storage, and keep the current published version and document ACL in the catalog service. Preserve heading hierarchy, page numbers, source locations, and table headers during parsing. Prefer paragraph and subsection boundaries when chunking. Start with chunks of 400–600 tokens and about 50 tokens of overlap where needed, then tune with labeled queries. For the multimodal variant, index OCR output and captions as searchable text and retain images, tables, and their locations on the page. If users can submit images as queries, add image vector retrieval and fuse its results with the text candidates.
2. Store the `tenant_id`, `doc_id`, `doc_version`, `chunk_id`, source location, and ACL metadata on every chunk. Derive `chunk_id` deterministically from the tenant, document ID, document version, chunker version, and chunk number so writes are idempotent on retry. Add the text to a BM25 inverted index and encode the title and body for the ANN index. Store the `embedding_version` with each vector and pair the query encoder with its matching index version.
3. Publish a new document version once both indexes are ready. Queries use the version published in the catalog service. Apply deletions there first and clean up the indexes asynchronously. When changing embedding models, backfill the new index and catch up on intervening changes. Verify retrieval quality before switching the query encoder and index together. [Microsoft Learn · RAG design and evaluation](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide)

## Handling a question

1. The gateway authenticates the user and verifies the tenant and conversation ownership. Resolve references using conversation content the user can currently access. For example, rewrite “What about the probation period?” as a standalone query that names the previous turn's topic. Run retrieval on every turn using current permissions and document versions. Use the previous answer to interpret context and ground factual claims in source material retrieved for the current turn. After access is revoked, remove history that depended on that document from both the rewriting and generation contexts.
2. Run BM25 and vector retrieval (query embedding → ANN) in parallel. Both paths enforce tenant isolation and push document permission filters down into retrieval. Take about 50 results from each, deduplicate by `chunk_id`, and fuse the two rankings with RRF. BM25 captures exact matches such as clause numbers and error codes, while ANN picks up synonymous wording. Recheck the merged candidates against the authoritative ACLs and published versions, then give about 20 to a cross-encoder for reranking. Select 5–8 distinct evidence chunks within the token budget. Add adjacent paragraphs from the same document if needed and recheck their permissions. [Weaviate · Hybrid search](https://docs.weaviate.io/weaviate/concepts/search/hybrid-search)
3. Clearly label system instructions, the user's question, and the evidence chunks with their IDs in the LLM prompt. Treat chunk contents as source material and require an evidence ID for each key claim. The server checks that each ID comes from this turn's evidence set and that the chunk supports the claim, then maps it to the source title, version, and page or subsection. Stream sentences after verification and reauthorize access when the user opens a citation link. If the evidence covers part of the question, answer the supported part. If evidence is insufficient, say the knowledge base does not contain enough information or ask the user to clarify. If a retrieval dependency times out, say that verification is temporarily unavailable. [AWS · RAG and source attribution](https://aws.amazon.com/what-is/retrieval-augmented-generation/)

**Caching and access revocation.** Scope retrieval and answer caches by tenant, user, permissions version, query, and index version. Also bind answer cache entries to the conversation context and generation settings. On a retrieval cache hit, recheck candidate permissions and document versions. On an answer cache hit, recheck all evidence used for generation, including chunks left uncited. Invalidate affected entries on access revocation or deletion. Recheck current permissions before sending source text, titles, summaries, or citations, and stop sending output if permissions change during streaming. If the authoritative permissions service is unavailable, stop using affected evidence.

## Choosing storage

- **Pinecone** suits teams that want managed vector indexing. Use namespaces to separate tenants and assess hybrid search, metadata filtering, and cost for the planned deployment. [Pinecone · Hybrid search](https://docs.pinecone.io/guides/search/hybrid-search) · [Pinecone · Multitenancy](https://docs.pinecone.io/guides/data/implement-multitenancy)
- **Weaviate** supports BM25 and vector fusion with managed and self-hosted options. Evaluate it early if the team needs to self-host and wants both retrieval paths in one service. [Weaviate · Hybrid search](https://docs.weaviate.io/weaviate/concepts/search/hybrid-search) · [Weaviate · Deployment](https://docs.weaviate.io/deploy)
- **Chroma** can start with local persistence and metadata filtering, making it suitable for an initial run with the corpus and evaluation suite. For production, validate hybrid search, concurrency, and access filtering against the planned version and operating mode. [Chroma · Clients](https://docs.trychroma.com/docs/run-chroma/clients) · [Chroma · Metadata filtering](https://docs.trychroma.com/docs/querying-collections/metadata-filtering)

Load-test each option with the same documents, queries, and ACL conditions. Compare Recall@K after filtering, p95 under concurrency, index update delay, and cost per thousand queries.

## Evaluation and follow-up questions

| Stage | Metrics or cases |
| --- | --- |
| Ingestion | Parsing success rate, p95 from source update to searchability, and the number of accesses after revocation (target 0) |
| Retrieval and reranking | Recall@50 and nDCG@10 after reranking against human-labeled evidence, segmented by exact terms, synonymous paraphrases, multi-turn queries, and how restrictive ACL filtering is |
| Generation | Human-rated answer accuracy, citation coverage of claims, the rate at which citations support their claims, and the correct abstention rate for unanswerable questions |
| Serving | p95 for the first verified sentence and complete answer, timeout rate, and cost per response. Test identical queries across tenants, follow-up questions after revocation, and warm caches |

A sample budget allocates 25 ms to authorization, 75 ms to rewriting, 100 ms to parallel retrieval, 100 ms to reranking and assembly, 450 ms to generating the first sentence, and 50 ms to verifying it, for about 800 ms. Budget `max(BM25, embedding + ANN)` for parallel retrieval, leave headroom for queueing and network time, and validate p95 with end-to-end load tests.

**Follow-up · Which stage caused an incorrect answer?** Replay a labeled question with fixed document versions. Check whether the correct paragraph made it into the combined retrieval results, then whether it reached the generator in the evidence set after reranking. Finally, pass the human-verified paragraph directly to the generator and inspect the answer and its citations. If the correct paragraph was 12th after fusion and 9th after reranking when only 8 chunks fit the context budget, tune reranking or the evidence budget first. Then compare recall after filtering, citation support, and first-sentence latency. The evaluation itself must fetch evidence using the permissions of the user associated with the question.

**Self-check.** A user receives a policy answer with a citation and is then removed from the document's access group. The index has yet to refresh, and the old cache entry still exists. The user asks, “What about the probation period?” Explain how current permissions constrain conversation rewriting, retrieval, and caching, and how you keep the earlier answer from being used as evidence.

See the previous note, [09 · Large-Scale Media Migration and GPU Data Pipelines](09-media-transfer-to-ml-compute.md).
