from app.models.stored_embedding import StoredEmbedding
from app.processing.chunking import DocumentChunk
from app.processing.embedding import DocumentEmbedding
from sqlalchemy.orm import Session, joinedload


class EmbeddingRetrievalService:
    """Service for loading stored embeddings from the database."""

    def __init__(
        self,
        db: Session,
    ) -> None:
        self._db = db

    def list(
        self,
        model_name: str | None = None,
    ) -> tuple[tuple[DocumentChunk, DocumentEmbedding], ...]:
        query = self._db.query(StoredEmbedding).options(
            joinedload(
                StoredEmbedding.stored_chunk,
            ),
        )

        if model_name is not None:
            query = query.filter(
                StoredEmbedding.model_name == model_name,
            )

        stored_embeddings = query.all()

        return tuple(
            (
                stored_embedding.stored_chunk.to_document_chunk(),
                stored_embedding.to_document_embedding(),
            )
            for stored_embedding in stored_embeddings
        )
