import pytest
from app.models.extracted_document import ExtractedDocument
from app.models.manual import Manual
from app.processing.chunking import DocumentChunk
from app.processing.embedding import DocumentEmbedding
from app.services.chunk_persistence_service import ChunkPersistenceService
from app.services.embedding_persistence_service import (
    EmbeddingPersistenceService,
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
    page_numbers: tuple[int, ...] = (1,),
    start_offset: int = 0,
    end_offset: int = 10,
) -> DocumentChunk:
    return DocumentChunk(
        chunk_id=chunk_id,
        text=text,
        page_numbers=page_numbers,
        start_offset=start_offset,
        end_offset=end_offset,
    )


def create_embedding(
    chunk_id: int,
    values: tuple[float, ...] = (
        0.1,
        0.2,
        0.3,
    ),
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
    chunk_service = ChunkPersistenceService(db_session)

    return chunk_service.create(
        extracted_document=document,
        chunks=(
            create_chunk(0, "Chunk 0"),
            create_chunk(1, "Chunk 1"),
        ),
    )


def test_create_persists_embeddings(db_session):
    document = create_extracted_document(db_session)

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    embeddings = (
        create_embedding(0, (1.0, 2.0)),
        create_embedding(1, (3.0, 4.0)),
    )

    service = EmbeddingPersistenceService(db_session)

    stored_embeddings = service.create(
        stored_chunks=stored_chunks,
        embeddings=embeddings,
    )

    assert len(stored_embeddings) == 2

    assert stored_embeddings[0].model_name == "test-model"
    assert stored_embeddings[0].vector == [1.0, 2.0]

    assert stored_embeddings[1].model_name == "test-model"
    assert stored_embeddings[1].vector == [3.0, 4.0]


def test_replace_removes_existing_embeddings(db_session):
    document = create_extracted_document(db_session)

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    service = EmbeddingPersistenceService(db_session)

    service.create(
        stored_chunks=stored_chunks,
        embeddings=(
            create_embedding(0, (1.0,)),
            create_embedding(1, (2.0,)),
        ),
    )

    db_session.flush()

    service.replace(
        stored_chunks=stored_chunks,
        embeddings=(create_embedding(0, (9.0,)),),
    )

    db_session.flush()

    assert len(stored_chunks[0].embeddings) == 1
    assert stored_chunks[0].embeddings[0].vector == [9.0]

    assert stored_chunks[1].embeddings == []


def test_vectors_are_serialized(db_session):
    document = create_extracted_document(db_session)

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    service = EmbeddingPersistenceService(db_session)

    service.create(
        stored_chunks=stored_chunks,
        embeddings=(
            create_embedding(
                0,
                (
                    0.1,
                    0.2,
                    0.3,
                ),
            ),
        ),
    )

    db_session.flush()

    stored = stored_chunks[0].embeddings[0]

    assert stored.vector == [
        0.1,
        0.2,
        0.3,
    ]


def test_embedding_order_is_preserved(db_session):
    document = create_extracted_document(db_session)

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    embeddings = (
        create_embedding(0, (1.0,)),
        create_embedding(1, (2.0,)),
    )

    service = EmbeddingPersistenceService(db_session)

    service.create(
        stored_chunks=stored_chunks,
        embeddings=embeddings,
    )

    db_session.flush()

    assert [
        embedding.stored_chunk.chunk_id
        for embedding in (stored_chunks[0].embeddings + stored_chunks[1].embeddings)
    ] == [
        0,
        1,
    ]


def test_replace_with_empty_embeddings(db_session):
    document = create_extracted_document(db_session)

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    service = EmbeddingPersistenceService(db_session)

    service.create(
        stored_chunks=stored_chunks,
        embeddings=(
            create_embedding(0),
            create_embedding(1),
        ),
    )

    db_session.flush()

    service.replace(
        stored_chunks=stored_chunks,
        embeddings=(),
    )

    db_session.flush()

    assert stored_chunks[0].embeddings == []
    assert stored_chunks[1].embeddings == []


def test_create_raises_for_unknown_chunk_id(db_session):
    document = create_extracted_document(db_session)

    stored_chunks = create_stored_chunks(
        db_session,
        document,
    )

    embeddings = (
        create_embedding(0),
        create_embedding(999),  # Non-existent chunk_id
    )

    service = EmbeddingPersistenceService(db_session)
    with pytest.raises(
        ValueError,
        match=r"No stored chunk found for chunk_id=999\.",
    ):
        service.create(
            stored_chunks=stored_chunks,
            embeddings=embeddings,
        )
