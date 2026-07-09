# ManualAI

ManualAI is a private multimodal manual management and retrieval-augmented
generation (RAG) system.

The project is being developed as a full-stack AI engineering and MLOps
learning project.

## Project Goals

The primary goals of ManualAI are to:

- Upload and privately store product manuals.
- Process PDF manuals and extract their contents.
- Search manuals using product information.
- Identify products from text and images.
- Answer questions using retrieval-augmented generation.
- Run AI models locally where appropriate.
- Explore machine learning, MLOps, testing, containerization, and deployment.

## Current Status

ManualAI is currently in the initial development phase.

The current focus is:

- Project and repository setup.
- Development environment configuration.
- Backend foundation.
- Basic frontend.
- Manual upload and storage.

## Planned Technology Stack

### Backend

- Python
- FastAPI
- SQLAlchemy
- SQLite

### Frontend

- HTML
- CSS
- JavaScript

### AI and Machine Learning

Planned technologies include:

- PyTorch
- Hugging Face Transformers
- Sentence Transformers
- FAISS
- Local language models

### Development and MLOps

Planned technologies include:

- pytest
- Docker
- Docker Compose
- GitHub Actions
- MLflow
- DVC

## Development Strategy

ManualAI is developed vertically in small working iterations.

The first major milestone is a complete workflow that allows a user to:

1. Open the web application.
2. Upload a PDF manual.
3. Store the manual locally.
4. Store manual metadata in SQLite.
5. Process the manual.
6. Generate embeddings.
7. Ask a question about the manual.
8. Retrieve relevant document chunks.
9. Generate a grounded answer.
10. Display references to the source pages.

## Project Structure

The project structure will evolve as new functionality is implemented.

```text
manual-ai/
├── backend/
├── frontend/
├── data/
├── docs/
├── scripts/
├── tests/
├── .editorconfig
├── .gitattributes
├── .gitignore
├── compose.yaml
├── pyproject.toml
└── README.md