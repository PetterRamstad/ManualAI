from app.models.extracted_document import ExtractedDocument
from app.models.manual import Manual
from app.processing.chunking import DocumentChunk
from app.processing.embedding import (
    DocumentEmbedding,
    QueryEmbedding,
)
from app.retrieval.cosine_similarity_searcher import CosineSimilaritySearcher
from app.services.chunk_persistence_service import ChunkPersistenceService
from app.services.embedding_persistence_service import (
    EmbeddingPersistenceService,
)
from app.services.embedding_retrieval_service import (
    EmbeddingRetrievalService,
)


def create_manual() -> Manual:
    return Manual(
        original_filename="manual.pdf",
        stored_filename="manual.pdf",
        file_path="manual.pdf",
        mime_type="application/pdf",
        file_size=100,
        status="uploaded",
    )


def create_chunk(
    chunk_id: int,
    text: str,
) -> DocumentChunk:
    return DocumentChunk(
        chunk_id=chunk_id,
        text=text,
        page_numbers=(1,),
        start_offset=0,
        end_offset=len(text),
    )


def create_embedding(
    chunk_id: int,
    values: tuple[float, ...],
    model_name: str = "test-model",
) -> DocumentEmbedding:
    return DocumentEmbedding(
        chunk_id=chunk_id,
        model_name=model_name,
        values=values,
    )


def create_extracted_document(
    db_session,
) -> ExtractedDocument:
    manual = create_manual()

    db_session.add(manual)
    db_session.flush()

    document = ExtractedDocument(
        manual=manual,
    )

    db_session.add(document)
    db_session.flush()

    return document


def create_stored_chunks(
    db_session,
    document: ExtractedDocument,
):
    return ChunkPersistenceService(
        db_session,
    ).create(
        extracted_document=document,
        chunks=(
            create_chunk(0, "Chunk 0"),
            create_chunk(1, "Chunk 1"),
            create_chunk(2, "Chunk 2"),
        ),
    )


def create_searcher(db_session) -> CosineSimilaritySearcher:
    retrieval_service = EmbeddingRetrievalService(
        db_session,
    )

    return CosineSimilaritySearcher(
        retrieval_service,
    )


def test_returns_most_similar_chunk(
    db_session,
):
    document = create_extracted_document(
        db_session,
    )

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    EmbeddingPersistenceService(
        db_session,
    ).create(
        stored_chunks,
        (
            create_embedding(
                0,
                (1.0, 0.0),
            ),
            create_embedding(
                1,
                (0.0, 1.0),
            ),
            create_embedding(
                2,
                (0.8, 0.2),
            ),
        ),
    )

    db_session.flush()

    query = QueryEmbedding(
        model_name="test-model",
        values=(1.0, 0.0),
    )

    results = create_searcher(
        db_session,
    ).search(query)

    assert results[0].chunk.chunk_id == 0


def test_results_are_sorted_by_similarity(
    db_session,
):
    document = create_extracted_document(
        db_session,
    )

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    EmbeddingPersistenceService(
        db_session,
    ).create(
        stored_chunks,
        (
            create_embedding(0, (1.0, 0.0)),
            create_embedding(1, (0.7, 0.3)),
            create_embedding(2, (0.0, 1.0)),
        ),
    )

    db_session.flush()

    query = QueryEmbedding(
        model_name="test-model",
        values=(1.0, 0.0),
    )

    results = create_searcher(
        db_session,
    ).search(query)

    scores = [result.similarity_score for result in results]

    assert scores == sorted(
        scores,
        reverse=True,
    )


def test_respects_limit(
    db_session,
):
    document = create_extracted_document(
        db_session,
    )

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    EmbeddingPersistenceService(
        db_session,
    ).create(
        stored_chunks,
        (
            create_embedding(0, (1.0,)),
            create_embedding(1, (0.9,)),
            create_embedding(2, (0.8,)),
        ),
    )

    db_session.flush()

    query = QueryEmbedding(
        model_name="test-model",
        values=(1.0,),
    )

    results = create_searcher(
        db_session,
    ).search(
        query,
        limit=2,
    )

    assert len(results) == 2


def test_empty_database_returns_empty_results(
    db_session,
):
    query = QueryEmbedding(
        model_name="test-model",
        values=(1.0,),
    )

    results = create_searcher(
        db_session,
    ).search(query)

    assert results == ()


def test_only_searches_requested_model(
    db_session,
):
    document = create_extracted_document(
        db_session,
    )

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    EmbeddingPersistenceService(
        db_session,
    ).create(
        stored_chunks,
        (
            create_embedding(
                0,
                (1.0,),
                model_name="model-a",
            ),
            create_embedding(
                1,
                (1.0,),
                model_name="model-b",
            ),
            create_embedding(
                2,
                (1.0,),
                model_name="model-b",
            ),
        ),
    )

    db_session.flush()

    query = QueryEmbedding(
        model_name="model-a",
        values=(1.0,),
    )

    results = create_searcher(
        db_session,
    ).search(query)

    assert len(results) == 1
    assert results[0].chunk.chunk_id == 0
