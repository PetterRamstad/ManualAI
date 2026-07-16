from app.models.manual import Manual
from app.services.document_processor import DocumentProcessor
from app.services.extraction_persistence import ExtractionPersistenceService
from app.services.pdf_extractor import PDFExtractor


class DefaultDocumentProcessor(DocumentProcessor):
    """Default implementation of the document processing pipeline.

    This implementation coordinates the extraction and persistence of a
    manual's text. It deliberately delegates all work to specialized
    services and does not contain business logic itself.

    Future versions may extend this pipeline with OCR, chunking,
    embedding generation, and other processing stages without changing
    the public interface.
    """

    def __init__(
        self,
        extractor: PDFExtractor,
        persistence: ExtractionPersistenceService,
    ) -> None:
        self._extractor = extractor
        self._persistence = persistence

    def process(self, manual: Manual) -> None:
        """Extract and persist the manual."""

        extraction = self._extractor.extract(manual.file_path)

        self._persistence.replace(
            manual=manual,
            extraction=extraction,
        )