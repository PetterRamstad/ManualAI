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

## Phase F: Local image understanding (multimodal)

Goal: answer questions that depend on the images in a manual (figures, wiring diagrams, labelled photos of controls and parts), not only on its text, with every model running locally.

Constraints:

- **Local only.** Image understanding runs on the user's machine (for example a vision-language model served through Ollama). No manual pages or images are sent to an external API.
- **Measured, not assumed.** A model or stage is adopted only if it improves a fixed benchmark (see `docs/evaluation/retrieval-evaluation.md`); PM209 stays a separate evaluation set, as `AGENTS.md` requires.
- **Same architecture.** New stages follow the existing protocol, immutable-model and composition-root decisions (ADR-001, ADR-002, ADR-006).

Checklist:

- [ ] Extract embedded images and figure regions per page (the PyMuPDF page renderer already produces page images) and persist them with manual, page and bounding-box references.
- [ ] Define an `ImageDescriber` protocol and a local vision-language implementation; select the model by benchmark, with model name and version recorded in configuration and reports.
- [ ] Generate a text description per image and index it alongside text chunks, linked to its page, so the existing text retrieval can find figures.
- [ ] Evaluate an image-embedding retriever (CLIP/SigLIP-class model) as a separate, optional experiment against the text-description baseline.
- [ ] Pass the retrieved image (or its description) to a local multimodal model at answer time, and cite figures with manual, page and figure reference.
- [ ] Readiness check: report whether the configured vision model is available.
- [ ] Tests: protocol contract tests, a fake describer for unit tests, fixtures with redistributable images, and failure paths (model missing, unreadable image, timeouts).
- [ ] Evaluation: a hand-reviewed set of image-dependent questions; report answer accuracy and figure-citation correctness separately from text-only questions.
- [ ] Resource limits: document GPU/CPU and memory needs, batch size and processing time per page.

## Definition of done for Retrieval Experience

Retrieval Experience should not be considered complete until:

1. Retrieval behavior is measured on a fixed evaluation set.
2. The system can expose which evidence supported an answer.
3. Retrieval can be filtered without modifying the RAG pipeline.
4. ANN or vector-store search has a measured performance advantage where scale requires it.
5. Reranking is optional and benchmarked rather than assumed to improve results.
6. Failure/no-evidence behavior is explicitly tested.
