# ManualAI Overhaul Implementation Plan

**Status:** In progress  
**Source of truth:** `docs/audits/ManualAI_overhaul_audit.md` (the audit produced before implementation)  
**Implementation branch:** `overhaul/phase-0-governance-baseline`  
**Governing instructions:** `AGENTS.md`

This plan tracks the audit's recommendations as small, reviewable implementation phases. Do not mark an item complete until the change is present and its acceptance criteria have observable evidence. Static inspection is not a substitute for running tests.

## Working rules

- Preserve the current architecture unless evidence supports a targeted change.
- Keep each implementation unit focused and add regression tests with behavior changes.
- Do not claim a test, container check, benchmark, or independent review ran unless its result is available.
- Prefer reversible branch-based changes. Do not merge into `main`, deploy, or delete user data as part of this plan without explicit authorization.
- Use two substantive revision cycles as the default limit before reporting a blocker.
- Where independent agents are unavailable, perform clearly labelled planning, criticism, and verification passes without claiming separate-agent execution.

## Phase 0: Baseline and contract freeze

**Goal:** establish the real state of the repository before changing behavior.

- [ ] Record the starting commit and current branch.
- [ ] Run `uv sync --locked`.
- [ ] Run `uv run ruff check .`.
- [ ] Run `uv run pytest`; record test count, failures, duration, and environment.
- [ ] Run coverage if available and record the baseline rather than inventing a target.
- [ ] Validate `docker compose config`.
- [ ] Build and test the application using existing volumes, then use isolated clean test volumes if safe and available.
- [ ] Exercise upload, processing status, query, citation display, delete, and restart recovery.
- [ ] Capture OpenAPI and document route authentication policy.
- [ ] Inventory settings, migrations, models, fixtures, runtime wiring, and CI.
- [ ] Write results to `docs/audits/overhaul-baseline.md`.

**Exit gate:** baseline report is committed; all failures are categorized as existing failure, environment limitation, or newly discovered defect. No test status is guessed.

## Phase 1: Correctness, configuration, and security

- [ ] Decide and document the intended API-key policy, including behavior when `API_KEY` is unset.
- [ ] Apply route authentication consistently with the documented policy.
- [ ] Validate cross-field RAG request invariants at the API boundary.
- [ ] Wire embedding and Ollama settings explicitly into runtime adapters.
- [ ] Define liveness and readiness contracts; return a non-success status when required dependencies are not ready.
- [ ] Check configured model availability rather than only endpoint availability.
- [ ] Define background-task submission failure behavior after database commit.
- [ ] Define deletion and cleanup guarantees across source files and persisted records.
- [ ] Strengthen parser, upload limit, and safe error-path coverage.
- [ ] Add structured log context without secrets.

**Exit gate:** new regression tests pass, route and readiness contracts are documented, and failure paths have explicit outcomes.

## Phase 2: Processing pipeline reliability

- [ ] Define legal processing-job state transitions.
- [ ] Make processing/reprocessing idempotent or implement a tested replace-on-reprocess strategy.
- [ ] Test pending and interrupted job recovery.
- [ ] Test concurrent submissions and worker limits.
- [ ] Add or select small, redistributable fixtures for text PDFs, scanned PDFs, tables, malformed PDFs, and encrypted PDFs where supported.
- [ ] Record per-stage outcomes and duration.
- [ ] Add a safe cleanup/reconciliation command for incomplete processing.
- [ ] Document the in-process runner's deployment limits.

**Exit gate:** repeated processing and restart recovery produce predictable states and consistent derived-record counts.

## Phase 3: Retrieval backend boundary

- [ ] Define a stable vector/search adapter protocol.
- [ ] Keep SQL-backed cosine search as a reference baseline.
- [ ] Make an explicit decision: implement Qdrant fully or remove dormant Qdrant wiring until it is ready.
- [ ] If Qdrant is retained, define collection schema, vector dimension, payload metadata, and ID mapping.
- [ ] Implement and test backfill/re-index behavior.
- [ ] Keep writes, deletion, and re-indexing consistent across stores.
- [ ] Reject unsupported `retrieval_backend` values at startup.
- [ ] Test persistence across restart and parity against the reference implementation.

**Exit gate:** selected backend is real, documented, startup-validated, and integration-tested.

## Phase 4: Retrieval and generation evaluation

- [ ] Create a small hand-reviewed, versioned QA benchmark with answerable and unanswerable cases.
- [ ] Record data provenance and licensing; keep PM209 image-based data separate from ordinary PDF ingestion.
- [ ] Implement a reproducible evaluation command with deterministic report output.
- [ ] Capture Recall@K, MRR, hit rate, latency, and failure counts.
- [ ] Evaluate answerability, citation correctness, unsupported claims, and no-evidence behavior separately.
- [ ] Add hybrid retrieval and cross-encoder reranking only as isolated experiments.
- [ ] Compare each experiment to the same baseline and dataset.
- [ ] Record model versions, retrieval settings, and prompt version.

**Exit gate:** every quality change has a before/after report; no technique is accepted merely for being more sophisticated.

## Phase 5: Frontend and developer experience

- [ ] Improve upload, progress, error, empty-library, and no-evidence states.
- [ ] Make citations traceable to a manual and page/chunk.
- [ ] Document Ollama, model, database, OCR, and startup troubleshooting.
- [ ] Remove empty/dead frontend scaffolding or deliberately implement it, based on usage evidence.
- [ ] Add browser smoke tests for the primary workflow and errors.
- [ ] Check accessibility basics.
- [ ] Reconcile `.env.example` with actual settings and defaults.
- [ ] Document a clean-clone developer setup.

**Exit gate:** a new developer can run the documented setup and complete the primary workflow without inspecting implementation internals.

## Phase 6: Operational hardening

- [ ] State the intended deployment target and security posture.
- [ ] Pin or deliberately manage container image versions.
- [ ] Add container build CI and migration validation.
- [ ] Ensure health checks match the readiness contract.
- [ ] Document and test backup/restore.
- [ ] Add useful operational signals for processing failures, model errors, queue depth, and latency.
- [ ] If multiple API processes are in scope, replace the in-process runner with a durable queue/worker design before claiming multi-worker safety.
- [ ] Implement tenant isolation only if multi-user hosting is explicitly in scope.
- [ ] Confirm secrets, uploaded documents, databases, model caches, and downloaded datasets are not committed.

**Exit gate:** the operating model, recovery procedures, and deployment limits are documented and tested.

## Verification record

| Check | Status | Evidence |
|---|---|---|
| Repository baseline tests | NOT RUN | Requires execution in a project environment |
| Ruff | NOT RUN | Requires execution in a project environment |
| Docker Compose configuration/build | NOT RUN | Requires Docker runtime |
| Upload-to-answer end-to-end flow | NOT RUN | Requires runtime smoke test |
| Independent implementation review | PENDING | Review after the first code changes |
| Final overhaul acceptance | INCONCLUSIVE | All phase gates must be satisfied |

Allowed verification statuses: `PASS`, `PASS_WITH_LIMITATIONS`, `FAIL`, `INCONCLUSIVE`. Do not convert a not-run check to a pass based on source inspection alone.

## Definition of done

- [ ] Clean-clone setup works using documented instructions.
- [ ] Upload, processing, retrieval, generation, and citations work end to end on a known PDF.
- [ ] Failure and restart recovery keep processing status accurate.
- [ ] Reprocessing and deletion do not leave duplicate or stale derived data.
- [ ] API-key behavior is intentional and tested.
- [ ] Readiness reflects the dependencies required by the selected backend.
- [ ] Retrieval backend selection is real and integration-tested.
- [ ] No-evidence and prompt-injection behavior are tested.
- [ ] Retrieval/answer quality has a reproducible baseline and regression report.
- [ ] CI covers lint, tests, migration validation, and container build.
- [ ] User data, model caches, datasets, and secrets remain outside Git.
- [ ] Deferred features and deployment limitations are explicitly documented.
