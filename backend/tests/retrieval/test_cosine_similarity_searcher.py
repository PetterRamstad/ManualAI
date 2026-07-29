from app.processing.chunking import DocumentChunk
from app.processing.embedding import QueryEmbedding
from app.processing.embedding.models import DocumentEmbedding
from app.retrieval.cosine_similarity_searcher import CosineSimilaritySearcher
from tests.retrieval.fake_embedding_retrieval_service import (
    FakeEmbeddingRetrievalService,
)


def create_chunk(
    chunk_id: int,
    text: str,
) -> DocumentChunk:
    return DocumentChunk(
        chunk_id=chunk_id,
        page_numbers=(1,),
        start_offset=0,
        end_offset=len(text),
        text=text,
    )


def create_embedding(
    chunk: DocumentChunk,
    values: tuple[float, ...],
) -> DocumentEmbedding:
    return DocumentEmbedding(
        chunk_id=chunk.chunk_id,
        model_name="test-model",
        values=values,
    )


def test_returns_best_match() -> None:
    chunk1 = create_chunk(
        1,
        "Printer manual",
    )

    chunk2 = create_chunk(
        2,
        "Coffee machine",
    )

    embedding1 = create_embedding(
        chunk1,
        (1.0, 0.0),
    )

    embedding2 = create_embedding(
        chunk2,
        (0.0, 1.0),
    )

    searcher = CosineSimilaritySearcher(
        retrieval_service=FakeEmbeddingRetrievalService(
            embeddings=(
                (chunk1, embedding1),
                (chunk2, embedding2),
            ),
        ),
    )

    query = QueryEmbedding(
        model_name="test-model",
        values=(1.0, 0.0),
    )

    results = searcher.search(query)

    assert results[0].chunk == chunk1


def test_limit_is_respected() -> None: ...
