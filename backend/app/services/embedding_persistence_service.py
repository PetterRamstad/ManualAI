from app.models.stored_chunk import StoredChunk
from app.models.stored_embedding import StoredEmbedding
from app.processing.embedding import DocumentEmbedding
from sqlalchemy.orm import Session


class EmbeddingPersistenceService:
    """Persists document embeddings to the database."""

    def __init__(
        self,
        db: Session,
    ) -> None:
        self._db = db

    def create(
        self,
        stored_chunks: list[StoredChunk],
        embeddings: tuple[DocumentEmbedding, ...],
    ) -> list[StoredEmbedding]:
        """
        Persist embeddings for previously persisted chunks.

        The caller owns the surrounding transaction.
        """

        chunk_lookup = {chunk.chunk_id: chunk for chunk in stored_chunks}

        stored_embeddings: list[StoredEmbedding] = []

        for embedding in embeddings:
            stored_chunk = chunk_lookup.get(
                embedding.chunk_id,
            )

            if stored_chunk is None:
                raise ValueError(
                    f"No stored chunk found for chunk_id={embedding.chunk_id}."
                )

            stored_embeddings.append(
                StoredEmbedding.from_document_embedding(
                    stored_chunk=stored_chunk,
                    embedding=embedding,
                ),
            )

        self._db.add_all(stored_embeddings)
        self._db.flush()

        return stored_embeddings

    def replace(
        self,
        stored_chunks: list[StoredChunk],
        embeddings: tuple[DocumentEmbedding, ...],
    ) -> list[StoredEmbedding]:
        """
        Replace the embeddings belonging to the supplied chunks.

        The replacement occurs within the caller's transaction.
        """

        for stored_chunk in stored_chunks:
            stored_chunk.embeddings.clear()

        self._db.flush()

        return self.create(
            stored_chunks=stored_chunks,
            embeddings=embeddings,
        )
