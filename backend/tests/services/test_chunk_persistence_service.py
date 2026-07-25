from app.models.extracted_document import ExtractedDocument
from app.models.manual import Manual
from app.processing.chunking import DocumentChunk
from app.services.chunk_persistence_service import ChunkPersistenceService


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


def test_create_persists_chunks(db_session):
    document = create_extracted_document(db_session)

    chunks = (
        create_chunk(0, "Chunk 0"),
        create_chunk(1, "Chunk 1"),
    )

    service = ChunkPersistenceService(db_session)

    stored_chunks = service.create(
        extracted_document=document,
        chunks=chunks,
    )

    assert len(stored_chunks) == 2
    assert len(document.chunks) == 2

    assert stored_chunks[0].chunk_id == 0
    assert stored_chunks[0].text == "Chunk 0"

    assert stored_chunks[1].chunk_id == 1
    assert stored_chunks[1].text == "Chunk 1"


def test_replace_removes_existing_chunks(db_session):
    document = create_extracted_document(db_session)

    service = ChunkPersistenceService(db_session)

    service.create(
        extracted_document=document,
        chunks=(
            create_chunk(0, "Old"),
            create_chunk(1, "Old"),
        ),
    )

    db_session.flush()

    service.replace(
        extracted_document=document,
        chunks=(create_chunk(2, "New"),),
    )

    db_session.flush()

    assert len(document.chunks) == 1
    assert document.chunks[0].chunk_id == 2
    assert document.chunks[0].text == "New"


def test_page_numbers_are_serialized(db_session):
    document = create_extracted_document(db_session)

    service = ChunkPersistenceService(db_session)

    service.create(
        extracted_document=document,
        chunks=(
            create_chunk(
                0,
                "Chunk",
                page_numbers=(1, 2, 3),
            ),
        ),
    )

    db_session.flush()

    stored = document.chunks[0]

    assert stored.page_numbers == "1,2,3"


def test_chunk_order_is_preserved(db_session):
    document = create_extracted_document(db_session)

    chunks = tuple(create_chunk(i, f"Chunk {i}") for i in range(5))

    service = ChunkPersistenceService(db_session)

    service.create(
        extracted_document=document,
        chunks=chunks,
    )

    db_session.flush()

    assert [c.chunk_id for c in document.chunks] == [
        0,
        1,
        2,
        3,
        4,
    ]


def test_replace_with_empty_chunks(db_session):
    document = create_extracted_document(db_session)

    service = ChunkPersistenceService(db_session)

    service.create(
        extracted_document=document,
        chunks=(create_chunk(0, "Chunk"),),
    )

    db_session.flush()

    service.replace(
        extracted_document=document,
        chunks=(),
    )

    db_session.flush()

    assert document.chunks == []
