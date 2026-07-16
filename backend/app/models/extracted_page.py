from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.extracted_document import ExtractedDocument


class ExtractedPage(Base):
    __tablename__ = "extracted_pages"
    __table_args__ = (
        UniqueConstraint(
            "extracted_document_id",
            "page_number",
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
    )

    page_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    extracted_document: Mapped["ExtractedDocument"] = relationship(
        back_populates="pages",
    )
