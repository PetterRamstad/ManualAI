from typing import Protocol

from app.models.manual import Manual


class DocumentProcessor(Protocol):
    """Coordinates processing of an uploaded manual.

    A DocumentProcessor orchestrates the processing pipeline but does not
    implement the individual processing steps itself. Concrete implementations
    are expected to delegate work to specialized services such as PDF
    extraction, OCR, persistence, chunking, and embedding generation.

    Implementations should allow domain exceptions (for example,
    PDFExtractionError) to propagate to the caller.
    """

    def process(self, manual: Manual) -> None:
        """Process an uploaded manual.

        Parameters
        ----------
        manual
            The uploaded manual to process.

        Raises
        ------
        PDFExtractionError
            If text extraction fails.

        Any persistence-related exception
            If extracted content cannot be persisted.
        """
        ...