# ManualAI Overhaul Baseline

**Date:** 2026-10-11  
**Branch:** `overhaul/phase-0-governance-baseline`  
**Status:** Partial baseline, user-reported command success

## Commands

The user reported that the following commands worked:

```bash
uv sync --locked
uv run ruff check .
uv run pytest
docker compose config
```

Exact stdout/stderr, test counts, runtime versions, coverage percentage, Docker version, and starting commit SHA were not captured in the conversation. Therefore these are recorded as **user-reported successful**, not independently reproduced or independently verified.

## Known baseline limitations

- No complete upload-to-answer workflow was executed as part of this recorded baseline.
- No live Ollama model readiness test was captured.
- No clean-volume Docker start, migration-on-existing-database test, backup/restore test, or browser E2E test was captured.
- Baseline coverage percentage is unknown.

## Follow-up

After implementation, run lint, the full test suite with coverage, migration validation, Docker build, Compose config, and end-to-end smoke tests. Record actual outputs and distinguish failures caused by the environment from code regressions.
