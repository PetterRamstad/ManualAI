from app.models.extracted_document import ExtractedDocument
from app.models.stored_chunk import StoredChunk
from app.processing.chunking import DocumentChunk
from sqlalchemy.orm import Session


class ChunkPersistenceService:
    """Persists document chunks to the database."""

    def __init__(
        self,
        db: Session,
    ) -> None:
        self._db = db

    def create(
        self,
        extracted_document: ExtractedDocument,
        chunks: tuple[DocumentChunk, ...],
    ) -> list[StoredChunk]:
        """
        Persist chunks for an extracted document.

        The caller owns the surrounding transaction.
        """

        stored_chunks = [
            StoredChunk.from_document_chunk(
                extracted_document=extracted_document,
                chunk=chunk,
            )
            for chunk in chunks
        ]

        self._db.add_all(stored_chunks)
        self._db.flush()

        return stored_chunks

    def replace(
        self,
        extracted_document: ExtractedDocument,
        chunks: tuple[DocumentChunk, ...],
    ) -> list[StoredChunk]:
        """
        Replace the chunks belonging to an extracted document.

        The replacement occurs within the caller's transaction.
        """

        extracted_document.chunks.clear()
        self._db.flush()

        return self.create(
            extracted_document=extracted_document,
            chunks=chunks,
        )
