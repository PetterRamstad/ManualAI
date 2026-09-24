# ManualAI

ManualAI is a private document-management and RAG system for asking questions about uploaded manuals while keeping the retrieval pipeline inspectable.

## Architecture

```text
PDF
 ↓
Extraction / OCR
 ↓
Chunking
 ↓
Embedding
 ↓
Persistence
 ↓
Retrieval
 ├── Query embedding
 ├── Candidate retrieval
 ├── Score filtering
 └── Optional reranking
 ↓
Prompt construction
 ↓
LLM
 ↓
Answer + citations
```

The application is intentionally split into:

- `backend/`: FastAPI API, processing pipeline, retrieval, generation, persistence and evaluation.
- `frontend/`: lightweight browser UI served by FastAPI.
- `docs/`: architecture decisions and technical documentation.
- `data/`: runtime data, uploads and the local SQLite database.

## Current retrieval architecture

The Retrieval API uses explicit request/result models:

```text
RetrievalRequest
    ↓
QueryEmbeddingEngine
    ↓
Candidate search
    ↓
Score threshold
    ↓
Optional Reranker
    ↓
RetrievalResult[]
```

The current implementation keeps SQLite-backed exhaustive similarity search as a deterministic baseline. It is intentionally behind abstractions so an ANN/vector-store implementation can be introduced without changing the RAG pipeline contract.

## Run locally

Prerequisites:

- Python 3.12
- `uv`
- Ollama for answer generation
- Tesseract if OCR is required

Install:

```bash
uv sync
```

Start Ollama and pull the configured model:

```bash
ollama pull llama3.1:8b
```

Run the API:

```bash
uv run uvicorn app.main:app --app-dir backend --reload
```

Open:

```text
http://localhost:8000/
```

API docs:

```text
http://localhost:8000/docs
```

## Test

Run all tests:

```bash
uv run pytest
```

Run the retrieval tests:

```bash
uv run pytest backend/tests/retrieval
```

Run evaluation tests:

```bash
uv run pytest backend/tests/evaluation
```

## Lint

```bash
uv run ruff check .
```

## Docker

Build and run the current API stack:

```bash
docker compose up --build
```

The API is exposed on:

```text
http://localhost:8000
```

Runtime configuration is provided through environment variables. Do not commit `.env`, local databases, uploaded documents or model caches.

## Roadmap

The recommended next stages are:

1. Architecture cleanup and retrieval API stabilization
2. Vector-store / ANN adapter
3. Hybrid dense + sparse retrieval
4. Metadata and access filtering
5. Cross-encoder reranking
6. Retrieval and answer evaluation
7. Observability and operational hardening
8. Authentication, tenant isolation and production deployment

## Security

The application supports optional API-key protection through `API_KEY`.

Uploads should be treated as untrusted input. Production deployments should add authentication, authorization, upload scanning, quotas, retention rules, and encrypted storage as appropriate for the data classification.

## Evidence and evaluation

ManualAI should not treat a larger model or more retrieval stages as automatic improvements. Retrieval changes should be benchmarked against a fixed evaluation set using metrics such as Recall@K and MRR before being promoted.
