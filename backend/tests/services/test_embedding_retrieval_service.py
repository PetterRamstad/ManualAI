from app.models.extracted_document import ExtractedDocument
from app.models.manual import Manual
from app.processing.chunking import DocumentChunk
from app.processing.embedding import DocumentEmbedding
from app.services.chunk_persistence_service import ChunkPersistenceService
from app.services.embedding_persistence_service import (
    EmbeddingPersistenceService,
)
from app.services.embedding_retrieval_service import EmbeddingRetrievalService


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
    service = ChunkPersistenceService(db_session)

    return service.create(
        extracted_document=document,
        chunks=(
            create_chunk(0, "Chunk 0"),
            create_chunk(1, "Chunk 1"),
        ),
    )


def test_list_returns_all_embeddings(db_session):
    document = create_extracted_document(db_session)

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    persistence = EmbeddingPersistenceService(db_session)

    persistence.create(
        stored_chunks,
        (
            create_embedding(0, (1.0, 0.0)),
            create_embedding(1, (0.0, 1.0)),
        ),
    )

    db_session.flush()

    service = EmbeddingRetrievalService(db_session)

    embeddings = service.list()

    assert len(embeddings) == 2


def test_returns_document_chunk_objects(db_session):
    document = create_extracted_document(db_session)

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    EmbeddingPersistenceService(db_session).create(
        stored_chunks,
        (create_embedding(0, (1.0,)),),
    )

    db_session.flush()

    service = EmbeddingRetrievalService(db_session)

    chunk, embedding = service.list()[0]

    assert isinstance(chunk, DocumentChunk)
    assert isinstance(embedding, DocumentEmbedding)


def test_filter_by_model_name(db_session):
    document = create_extracted_document(db_session)

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    EmbeddingPersistenceService(db_session).create(
        stored_chunks,
        (
            create_embedding(
                0,
                (1.0,),
                model_name="model-a",
            ),
            create_embedding(
                1,
                (2.0,),
                model_name="model-b",
            ),
        ),
    )

    db_session.flush()

    service = EmbeddingRetrievalService(db_session)

    embeddings = service.list(
        model_name="model-a",
    )

    assert len(embeddings) == 1

    chunk, embedding = embeddings[0]

    assert chunk.chunk_id == 0
    assert embedding.model_name == "model-a"


def test_empty_database_returns_empty_list(
    db_session,
):
    service = EmbeddingRetrievalService(
        db_session,
    )

    assert service.list() == ()


def test_returns_embeddings_in_chunk_order(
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
            create_embedding(1, (2.0,)),
        ),
    )

    db_session.flush()

    service = EmbeddingRetrievalService(
        db_session,
    )

    results = service.list()

    assert [chunk.chunk_id for chunk, _ in results] == [
        0,
        1,
    ]
