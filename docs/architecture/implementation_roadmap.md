# ManualAI Implementation Roadmap

This roadmap combines the current project analysis, research recommendations and the existing Phase 10 Retrieval Experience plan.

## Phase A: Stabilization

- [x] Consolidate dependency wiring
- [x] Introduce `RetrievalRequest`
- [x] Introduce `RetrievalResult`
- [x] Introduce `Reranker` protocol
- [x] Add score threshold support
- [x] Add retrieval configuration
- [x] Update API schema
- [x] Add readiness endpoint
- [x] Add baseline retrieval metrics
- [x] Expand browser UI
- [x] Add project README

## Phase B: Retrieval infrastructure

- [ ] Define `VectorStore` / ANN protocol
- [ ] Implement Qdrant adapter
- [ ] Add migration/synchronization strategy
- [ ] Add performance benchmark: exhaustive vs ANN
- [ ] Add metadata filtering
- [ ] Verify deletion and re-indexing consistency

## Phase C: Search quality

- [ ] Add BM25/sparse retriever
- [ ] Add rank fusion
- [ ] Add cross-encoder reranker
- [ ] Compare latency and Recall@K / MRR
- [ ] Make candidate depth configurable
- [ ] Add retrieval evaluation dataset versioning

## Phase D: Grounded generation

- [ ] Strengthen citation mapping from result to source document/page
- [ ] Add no-evidence behavior
- [ ] Add answer-grounding tests
- [ ] Add prompt-injection resilience tests
- [ ] Add structured answer metadata

## Phase E: Production hardening

- [ ] Authentication
- [ ] Authorization / document access filters
- [ ] Upload quotas and MIME/content validation
- [ ] Retention and deletion policy
- [ ] Structured request IDs
- [ ] Metrics and latency tracing
- [ ] Containerized deployment
- [ ] Secret management
- [ ] Backup/recovery tests

## Definition of done for Retrieval Experience

Retrieval Experience should not be considered complete until:

1. Retrieval behavior is measured on a fixed evaluation set.
2. The system can expose which evidence supported an answer.
3. Retrieval can be filtered without modifying the RAG pipeline.
4. ANN or vector-store search has a measured performance advantage where scale requires it.
5. Reranking is optional and benchmarked rather than assumed to improve results.
6. Failure/no-evidence behavior is explicitly tested.
