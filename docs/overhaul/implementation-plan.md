# ManualAI Overhaul Implementation Plan

**Status:** Implementation in progress, verification pending  
**Source of truth:** the original overhaul audit and this checklist  
**Branch:** `overhaul/phase-0-governance-baseline`  
**Governance:** `AGENTS.md`

Checkboxes indicate source changes or documented decisions, not proof that tests pass. Verification status is recorded separately. The user reported that the initial baseline commands worked, but exact outputs and counts were not provided, so those checks are recorded as user-reported rather than independently verified.

## Working rules

- Keep changes on the overhaul branch until reviewed.
- Preserve the architecture unless evidence justifies a change.
- Add regression tests for behavior changes.
- Do not claim tests, containers, benchmarks, or reviews ran without observable evidence.
- Use two substantive revision cycles as the default limit before escalating a blocker.
- Where separate agents are unavailable, use labelled review passes rather than claiming agent independence.

## Phase 0: Baseline and contract freeze

- [x] User reports `uv sync --locked`, `uv run ruff check .`, `uv run pytest`, and `docker compose config` worked.
- [x] Confirmed existing test, lint, dependency, and Compose commands in repository documentation/CI.
- [ ] Record baseline commit SHA and exact environment.
- [ ] Record exact test count, lint output, coverage, and Compose output in `docs/audits/overhaul-baseline.md`.
- [ ] Exercise full upload, processing, query, citations, deletion, and restart recovery end to end.

**Phase status:** PARTIAL. The user-reported commands worked, but output was not captured in this conversation and end-to-end smoke tests are outstanding.

## Phase 1: Correctness, configuration, and security

- [x] Apply API-key dependency to the manual-list route.
- [x] Fail closed for protected routes in production when API_KEY is missing; preserve keyless development mode.
- [x] Add cross-field validation for explicit `candidate_k < top_k` RAG requests.
- [x] Wire embedding model, device, and batch size into document-processing and query embedding runtimes.
- [x] Wire Ollama host, model name, and timeout into the generation runtime.
- [x] Return HTTP 503 from readiness when required components are unavailable.
- [x] Check that the configured Ollama model is present.
- [x] Define failed background submission behavior: retain the durable pending job for recovery and log context.
- [x] Add source/chunk/page metadata and explicit untrusted-context guidance to the generation prompt.
- [x] Add tests for request bounds, API-key policy, prompt metadata, no-evidence context, runtime settings, and resolved retrieval limits.
- [ ] Test deletion failure/reconciliation behavior and all upload/parser failure paths.
- [ ] Run the new tests and full suite; fix any regressions.
- [ ] Confirm the configured model tag behavior against a live Ollama response.

**Phase status:** IMPLEMENTED IN SOURCE, NOT VERIFIED. Regression tests have been added but not executed here.

## Phase 2: Processing pipeline reliability

- [x] Keep the durable pending job when immediate in-process submission fails, and log the job/manual IDs.
- [x] Document that the in-process runner is intended for a single API process.
- [ ] Define and enforce legal processing-job state transitions.
- [ ] Prove repeated processing replaces rather than duplicates extracted documents, chunks, and embeddings.
- [ ] Test pending and interrupted-job recovery, including submission failure during recovery.
- [ ] Test concurrent submissions and worker limits.
- [ ] Add redistributable fixtures for text PDFs, scanned PDFs, tables, malformed PDFs, and encrypted PDFs where supported.
- [ ] Add per-stage timing/outcome metrics.
- [ ] Add a safe reconciliation command for stale jobs and orphaned files.
- [ ] Run processing and restart recovery tests.

**Phase status:** PARTIAL. Submission-failure handling and deployment limitations are documented; reliability proof and additional recovery features remain.

## Phase 3: Retrieval backend boundary

- [x] Make the implementation decision explicit: SQLite is the only supported backend until a Qdrant adapter exists.
- [x] Reject unsupported `RETRIEVAL_BACKEND` values at application creation.
- [x] Remove the unused Qdrant service and environment wiring from Compose and `.env.example`.
- [x] Keep SQLite exhaustive cosine similarity as the reference baseline.
- [ ] Add a stable backend adapter protocol if/when a second backend is implemented.
- [ ] Add Qdrant collection schema, ID mapping, payload design, backfill, delete synchronization, and persistence tests before reintroducing it.
- [ ] Add retrieval backend parity tests and performance benchmarks if a second backend is adopted.

**Phase status:** SQLITE BASELINE CLARIFIED. Qdrant is deliberately deferred, not implemented. It must not be advertised as active.

## Phase 4: Retrieval and generation evaluation

- [x] Improve prompt source metadata and no-evidence instructions.
- [x] Add unit tests for prompt source metadata and empty retrieval context.
- [ ] Create a hand-reviewed, versioned QA benchmark with real corpus chunk IDs and answerable/unanswerable examples.
- [ ] Record benchmark data provenance and licensing; keep PM209 separate from the ordinary PDF ingestion corpus.
- [x] Implement an API-based JSONL evaluation command (`backend/scripts/evaluate_retrieval.py`).
- [x] Report Recall@K, MRR, hit rate, latency, and API failure counts from the runner.
- [x] Document benchmark schema, command usage, and interpretation limits in `docs/evaluation/retrieval-evaluation.md`.
- [x] Add unit tests for benchmark JSONL parsing and validation.
- [ ] Evaluate answerability, citation correctness, unsupported claims, and no-evidence behavior separately.
- [ ] Evaluate hybrid search and cross-encoder reranking as isolated experiments against the fixed baseline.
- [ ] Record model, embedding, retrieval, and prompt versions in reports.

**Phase status:** PROMPT HARDENING AND EVALUATION RUNNER IMPLEMENTED. A real, hand-reviewed benchmark and answer-grounding evaluation remain outstanding.

## Phase 5: Frontend and developer experience

- [x] Update README with local setup, test commands, runtime limits, API-key behavior, and current retrieval backend support.
- [x] Add an API-key input to the frontend and attach it to protected requests using session storage.
- [x] Route file downloads through an authenticated fetch instead of an unauthenticated direct link.
- [x] Align the frontend's processing polling with the persisted `pending` job state.
- [x] Display source name alongside cited chunk ID and page numbers.
- [x] Explain that prompts reduce but do not eliminate hallucinations or prompt injection risk.
- [ ] Improve upload/progress/error/empty-library/no-evidence UI states.
- [ ] Make citations clickable and traceable to a manual and page/chunk in the frontend.
- [ ] Remove or implement unused frontend scaffolding based on a confirmed usage review.
- [ ] Add browser smoke tests for primary workflows and errors.
- [ ] Review accessibility.
- [ ] Verify every `.env.example` setting against runtime configuration and defaults.
- [ ] Validate the clean-clone developer workflow.

**Phase status:** DOCUMENTATION AND BASIC API-KEY/SOURCE UI UPDATED. Browser tests, richer progress/error UX, and accessibility review remain.

## Phase 6: Operational hardening

- [x] Require an API key in production mode for protected endpoints.
- [x] Make Compose require a non-empty `API_KEY`.
- [x] Add an overhaul-branch CI trigger.
- [x] Add coverage reporting, Alembic migration upgrade, and Docker image build steps to CI.
- [x] Keep the Compose health check on unauthenticated liveness endpoint; readiness has a separate status contract.
- [ ] Run CI and fix failures. (PR opened; workflow result not yet available.)
- [ ] Deliberately pin/manage Ollama and other base image versions; current Ollama image still uses `latest`.
- [ ] Add tested backup/restore documentation.
- [ ] Add useful processing, model-error, latency, and worker metrics.
- [ ] Replace the in-process runner with a durable queue before claiming multi-process safety.
- [ ] Verify secrets, uploads, databases, model caches, and datasets are not tracked.
- [ ] Define deployment target and security posture.

**Phase status:** CI AND SECURITY DEFAULTS UPDATED, OPERATIONAL VERIFICATION PENDING.

## Verification record

| Check | Status | Evidence |
|---|---|---|
| Baseline install/lint/tests/Compose config | USER-REPORTED PASS | User said the four commands worked; exact logs/counts not supplied |
| New API-key tests | NOT RUN | `backend/tests/core/test_security.py` added |
| New RAG request validation tests | NOT RUN | `backend/tests/schemas/test_rag_request.py` added |
| New prompt tests | NOT RUN | `backend/tests/generation/builders/test_default_prompt_builder.py` updated |
| Retrieval evaluation loader tests | NOT RUN | `backend/tests/evaluation/test_retrieval_evaluation.py` added |
| Runtime configuration tests | NOT RUN | `backend/tests/rag/test_runtime_configuration.py` added |
| Full pytest suite after changes | NOT RUN | Requires project execution or CI |
| Ruff after changes | NOT RUN | Requires project execution or CI |
| Alembic migration check | NOT RUN | CI step added |
| Docker image build | NOT RUN | CI step added |
| Live Ollama readiness/model check | NOT RUN | Requires live service |
| Full upload-to-answer smoke test | NOT RUN | Requires runtime |
| Independent source review | PENDING | Candidate changes need review after CI |
| Final overhaul acceptance | INCONCLUSIVE | Phase exit gates remain open |

Allowed final verification outcomes: `PASS`, `PASS_WITH_LIMITATIONS`, `FAIL`, `INCONCLUSIVE`.

## Definition of done

- [ ] Clean-clone setup works with documented instructions.
- [ ] Upload, processing, retrieval, generation, and citations work end to end on a known PDF.
- [ ] Failure and restart recovery keep job state accurate.
- [ ] Reprocessing and deletion leave no duplicate/stale derived data or unhandled orphan files.
- [ ] API-key behavior is intentional and tested.
- [ ] Readiness reflects required dependencies and configured model availability.
- [x] Retrieval backend selection does not pretend that an unimplemented backend is active.
- [ ] No-evidence and prompt-injection behavior is tested end to end.
- [ ] Retrieval/answer quality has a reproducible baseline and regression report from a real reviewed benchmark.
- [ ] CI passes lint, tests, migration validation, and container build.
- [ ] User data, model caches, datasets, and secrets remain outside Git.
- [ ] Deferred features and deployment limitations are explicitly documented.
