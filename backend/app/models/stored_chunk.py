from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.processing.chunking.models import DocumentChunk

if TYPE_CHECKING:
    from app.models.extracted_document import ExtractedDocument
    from app.models.stored_embedding import StoredEmbedding


class StoredChunk(Base):
    __tablename__ = "stored_chunks"

    __table_args__ = (
        UniqueConstraint(
            "extracted_document_id",
            "chunk_id",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    extracted_document_id: Mapped[int] = mapped_column(
        ForeignKey(
            "extracted_documents.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    embeddings: Mapped[list["StoredEmbedding"]] = relationship(
        back_populates="stored_chunk",
        cascade="all, delete-orphan",
    )

    chunk_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    page_numbers: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    start_offset: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    end_offset: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    extracted_document: Mapped["ExtractedDocument"] = relationship(
        back_populates="chunks",
    )

    @classmethod
    def from_document_chunk(
        cls,
        extracted_document: "ExtractedDocument",
        chunk: DocumentChunk,
    ) -> "StoredChunk":
        return cls(
            extracted_document=extracted_document,
            chunk_id=chunk.chunk_id,
            text=chunk.text,
            page_numbers=cls.serialize_page_numbers(
                chunk.page_numbers,
            ),
            start_offset=chunk.start_offset,
            end_offset=chunk.end_offset,
        )

    def to_document_chunk(self) -> DocumentChunk:
        return DocumentChunk(
            chunk_id=self.chunk_id,
            text=self.text,
            page_numbers=self.deserialize_page_numbers(
                self.page_numbers,
            ),
            start_offset=self.start_offset,
            end_offset=self.end_offset,
        )

    @staticmethod
    def serialize_page_numbers(
        page_numbers: tuple[int, ...],
    ) -> str:
        return ",".join(str(page) for page in page_numbers)

    @staticmethod
    def deserialize_page_numbers(
        value: str,
    ) -> tuple[int, ...]:
        if not value:
            return ()

        return tuple(int(page) for page in value.split(","))
