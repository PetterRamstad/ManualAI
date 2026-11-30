# ManualAI

ManualAI is a private document-management and retrieval-augmented generation (RAG) system for asking questions about uploaded manuals while keeping the retrieval pipeline inspectable.

ManualAI is intended to be **multimodal and fully local**: besides the text in a manual, it should understand its images (figures, diagrams, photos of controls and parts) with a vision-language model that runs on the user's own machine, so no manual content is sent to an external service. **Status:** text extraction and OCR of scanned pages are implemented; local image understanding is planned and not yet implemented. See [Phase F in the roadmap](docs/architecture/implementation_roadmap.md#phase-f-local-image-understanding-multimodal).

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

- `backend/`: FastAPI API, processing pipeline, retrieval, generation, persistence and evaluation.
- `frontend/`: lightweight browser UI served by FastAPI.
- `docs/`: architecture decisions, technical documentation, and the overhaul plan.
- `data/`: runtime data, uploads and the local SQLite database. Keep this directory out of version control.

## Requirements

- Python 3.12
- `uv`
- Ollama and the configured language model
- Tesseract if OCR is required
- Docker Engine / Docker Compose for the containerized setup

## Local development

Create a local environment file and set a development API key if you want authentication enabled locally:

```bash
cp .env.example .env
uv sync --locked
ollama pull llama3.1:8b
uv run uvicorn app.main:app --app-dir backend --reload
```

Open the frontend at `http://localhost:8000/` and API documentation at `http://localhost:8000/docs`.

The local default retrieval backend is SQLite-backed exhaustive cosine similarity. Although earlier configuration included Qdrant, Qdrant is not currently implemented as a retrieval adapter. Setting `RETRIEVAL_BACKEND` to anything other than `sqlite` is rejected at startup. Do not assume a vector database is active merely because a service or setting exists.

## Testing and lint

```bash
uv run ruff check .
uv run pytest
uv run pytest --cov=backend/app --cov-report=term-missing
```

## Docker Compose

Set a non-empty `API_KEY` in your local `.env` file before starting the production-mode Compose stack:

```bash
docker compose config
docker compose up --build
```

The API is exposed on `http://localhost:8000`. Compose requires the key because the application fails closed for protected API routes in production if no key is configured. The health endpoint remains unauthenticated for container health checks.

The Compose health check currently checks process/API liveness. Use `/api/v1/health/ready` to inspect readiness, including the configured Ollama model. Ollama must have the configured model pulled before the application can serve RAG queries.

## Runtime behavior and limitations

- Uploaded manuals and processing jobs are persisted before work is submitted. If in-process submission fails, the pending job remains available for startup recovery; the upload request can return an error even though the manual record exists. Check the processing status endpoint before retrying an upload.
- The processing runner is in-process and intended for a single application process. Do not run multiple API workers against the same database and assume safe job claiming.
- Manual deletion removes relationally owned records through SQLAlchemy relationships and then attempts to remove the source file. File-system deletion failures are logged and require operational cleanup.
- API-key authentication is a shared-key gate, not per-user authorization or tenant isolation.
- The current retrieval baseline does not include hybrid search or a cross-encoder reranker.
- Images in manuals are currently only read through OCR (text in the image). Understanding figures, diagrams and photos with a local vision-language model is planned, not implemented.
- RAG answers must be evaluated for groundedness and citation correctness; prompt instructions alone do not guarantee either.

## Security

Treat uploaded PDFs and retrieved text as untrusted. Never commit `.env`, secrets, databases, uploaded documents, model caches, or downloaded datasets. Production deployments should additionally define access control, upload scanning, quotas, retention, backup/restore, and data classification requirements.

## Evaluation and roadmap

Do not assume that a larger model or additional retrieval stages automatically improve quality. Compare retrieval changes against a fixed, versioned benchmark with metrics such as Recall@K and MRR, and evaluate answer grounding and citation accuracy separately.

The active implementation checklist is [docs/overhaul/implementation-plan.md](docs/overhaul/implementation-plan.md). Repository coding and implementation governance is in [AGENTS.md](AGENTS.md).
