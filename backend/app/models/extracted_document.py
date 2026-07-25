from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.extracted_page import ExtractedPage
    from app.models.manual import Manual
    from app.models.stored_chunk import StoredChunk


def utc_now() -> datetime:
    return datetime.now(UTC)


class ExtractedDocument(Base):
    chunks: Mapped[list["StoredChunk"]] = relationship(
        back_populates="extracted_document",
        cascade="all, delete-orphan",
    )

    __tablename__ = "extracted_documents"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    manual_id: Mapped[int] = mapped_column(
        ForeignKey(
            "manuals.id",
            ondelete="CASCADE",
        ),
        unique=True,
        nullable=False,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    manual: Mapped["Manual"] = relationship(
        back_populates="extracted_document",
    )

    pages: Mapped[list["ExtractedPage"]] = relationship(
        back_populates="extracted_document",
        cascade="all, delete-orphan",
    )
