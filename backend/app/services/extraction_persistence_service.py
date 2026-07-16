from app.extraction.models import ExtractionResult
from app.models.extracted_document import ExtractedDocument
from app.models.extracted_page import ExtractedPage
from app.models.manual import Manual
from sqlalchemy.orm import Session


class ExtractionPersistenceService:
    """Persists extracted manual content to the database."""

    def __init__(
        self,
        db: Session,
    ) -> None:
        self._db = db

    def create(
        self,
        manual: Manual,
        extraction: ExtractionResult,
    ) -> ExtractedDocument:
        """
        Persist a newly extracted document.

        The caller owns the surrounding transaction.
        """

        document = self._build_document(
            manual=manual,
            extraction=extraction,
        )

        self._db.add(document)
        self._db.flush()

        return document

    """
    Persist a new extraction for a manual that does not yet have one.

    If an extraction already exists, use replace().
    """

    def replace(
        self,
        manual: Manual,
        extraction: ExtractionResult,
    ) -> ExtractedDocument:
        """
        Replace the current extraction for a manual.

        The replacement occurs within the caller's transaction.
        """

        existing_document = manual.extracted_document

        if existing_document is not None:
            self._db.delete(existing_document)
            self._db.flush()

        return self.create(
            manual=manual,
            extraction=extraction,
        )

    def _build_document(
        self,
        manual: Manual,
        extraction: ExtractionResult,
    ) -> ExtractedDocument:
        """
        Build an ExtractedDocument ORM graph from an ExtractionResult.
        """

        document = ExtractedDocument(
            manual=manual,
        )

        document.pages.extend(
            ExtractedPage(
                page_number=page.page_number,
                text=page.text,
            )
            for page in extraction.pages
        )

        return document
