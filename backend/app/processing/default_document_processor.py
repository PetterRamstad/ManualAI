from pathlib import Path

from sqlalchemy.orm import Session

from app.extraction.extractor import PDFExtractor
from app.models.manual import Manual
from app.processing.chunking.chunker import Chunker
from app.processing.document_processor import DocumentProcessor
from app.services.extraction_persistence_service import (
    ExtractionPersistenceService,
)


class DefaultDocumentProcessor(DocumentProcessor):
    """Default implementation of the document processing pipeline."""

    def __init__(
        self,
        extractor: PDFExtractor,
        chunker: Chunker,
    ) -> None:
        self._extractor = extractor
        self._chunker = chunker

    def process(
        self,
        db: Session,
        manual: Manual,
    ) -> None:
        extraction = self._extractor.extract(
            Path(manual.file_path),
        )

        persistence_service = ExtractionPersistenceService(db)

        persistence_service.replace(
            manual=manual,
            extraction=extraction,
        )

        chunks = self._chunker.chunk(extraction)

        # Chunk persistence will be added in the next phase.
        _ = chunks
