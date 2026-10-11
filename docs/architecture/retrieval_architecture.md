# Retrieval Architecture

## Goal

Improve retrieval quality and flexibility without coupling the RAG orchestration layer to a specific search implementation.

## Current architecture

```text
RAGPipeline
  ↓
Retriever
  ↓
RetrievalRequest
  ↓
QueryEmbeddingEngine
  ↓
SimilaritySearcher
  ↓
Candidate Retrieval
  ↓
Score Threshold
  ↓
Reranker
  ↓
RetrievalResult
```

## Contracts

### RetrievalRequest

Contains:

- query
- top_k
- candidate_k
- score_threshold
- filters

The model is immutable and validates its invariants.

### RetrievalResult

Contains:

- chunk
- retrieval_score
- rank
- source

The result model is intentionally independent of the similarity-search implementation.

## Why the current SQLite search remains

The current exhaustive cosine search provides:

- deterministic behavior
- a simple reference implementation
- a useful baseline for evaluation
- a low-complexity integration test target

It should not be assumed to be the production scaling strategy.

## Planned retrieval evolution

```text
Dense baseline
    ↓
ANN/vector store
    ↓
Metadata filtering
    ↓
Sparse retrieval / BM25
    ↓
Hybrid fusion
    ↓
Reranking
    ↓
Evaluation
```

Each stage should be benchmarked against the previous stage.

## Reranking

The `Reranker` protocol allows a second-pass ranking implementation without coupling the retriever to a specific model.

The current default is `IdentityReranker`, which preserves baseline behavior.

A future implementation can use a cross-encoder after candidate retrieval.

## Vector-store boundary

The intended long-term boundary is:

```text
EmbeddingRepository / VectorStore
            ↓
      SimilaritySearcher
            ↓
          Retriever
```

The application should be able to replace SQLite-backed exhaustive search with Qdrant, pgvector, FAISS, Milvus or another store through an adapter rather than rewriting the RAG pipeline.

## Evaluation principle

Every retrieval improvement should have a measurable hypothesis.

Example:

```text
Baseline:
Recall@5 = X
MRR = Y

Change:
Add hybrid retrieval

Target:
Recall@5 > X
MRR > Y
```

A technique should not be adopted merely because it is commonly used in RAG systems.
