from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.processing.embedding.models import DocumentEmbedding

if TYPE_CHECKING:
    from app.models.stored_chunk import StoredChunk


class StoredEmbedding(Base):
    __tablename__ = "stored_embeddings"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    stored_chunk_id: Mapped[int] = mapped_column(
        ForeignKey(
            "stored_chunks.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    model_name: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    values: Mapped[list[float]] = mapped_column(
        JSON,
        nullable=False,
    )

    stored_chunk: Mapped["StoredChunk"] = relationship(
        back_populates="embeddings",
    )

    @classmethod
    def from_document_embedding(
        cls,
        stored_chunk: "StoredChunk",
        embedding: DocumentEmbedding,
    ) -> "StoredEmbedding":
        return cls(
            stored_chunk=stored_chunk,
            model_name=embedding.model_name,
            values=[float(value) for value in embedding.values],
        )

    def to_document_embedding(self) -> DocumentEmbedding:
        return DocumentEmbedding(
            chunk_id=self.stored_chunk.chunk_id,
            model_name=self.model_name,
            values=tuple(float(value) for value in self.values),
        )
