from app.models.extracted_document import ExtractedDocument
from app.models.manual import Manual
from app.processing.chunking import DocumentChunk
from app.processing.embedding import (
    DocumentEmbedding,
    QueryEmbedding,
)
from app.retrieval.cosine_similarity_searcher import (
    CosineSimilaritySearcher,
)
from app.retrieval.simple_retriever import SimpleRetriever
from app.services.chunk_persistence_service import ChunkPersistenceService
from app.services.embedding_persistence_service import (
    EmbeddingPersistenceService,
)
from app.services.embedding_retrieval_service import (
    EmbeddingRetrievalService,
)
from tests.retrieval.fake_query_embedding_engine import (
    FakeQueryEmbeddingEngine,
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
            create_chunk(0, "Printer manual"),
            create_chunk(1, "Coffee machine"),
            create_chunk(2, "Vacuum cleaner"),
        ),
    )


def create_retriever(
    db_session,
    query_embedding: QueryEmbedding,
) -> SimpleRetriever:
    embedder = FakeQueryEmbeddingEngine(
        embedding=query_embedding,
    )

    searcher = CosineSimilaritySearcher(
        retrieval_service=EmbeddingRetrievalService(
            db_session,
        ),
    )

    return SimpleRetriever(
        embedder=embedder,
        searcher=searcher,
    )


def test_retrieve_returns_best_match(
    db_session,
) -> None:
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
            create_embedding(1, (0.0, 1.0)),
            create_embedding(2, (0.8, 0.2)),
        ),
    )

    db_session.flush()

    retriever = create_retriever(
        db_session,
        QueryEmbedding(
            model_name="test-model",
            values=(1.0, 0.0),
        ),
    )

    results = retriever.retrieve("printer")

    assert len(results) == 3
    assert results[0].chunk.chunk_id == 0


def test_retrieve_respects_limit(
    db_session,
) -> None:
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
            create_embedding(1, (0.0, 1.0)),
            create_embedding(2, (0.8, 0.2)),
        ),
    )

    db_session.flush()

    retriever = create_retriever(
        db_session,
        QueryEmbedding(
            model_name="test-model",
            values=(1.0, 0.0),
        ),
    )

    results = retriever.retrieve(
        "printer",
        limit=2,
    )

    assert len(results) == 2


def test_retrieve_returns_empty_when_database_is_empty(
    db_session,
) -> None:
    retriever = create_retriever(
        db_session,
        QueryEmbedding(
            model_name="test-model",
            values=(1.0,),
        ),
    )

    results = retriever.retrieve(
        "printer",
    )

    assert results == ()
