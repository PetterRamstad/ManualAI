from pathlib import Path
from typing import Protocol

from app.extraction.models import ExtractionResult


class OCRExtractor(Protocol):
    """Extract text from scanned PDF documents using OCR."""

    def extract(self, pdf_path: Path) -> ExtractionResult:
        """Extract text from a scanned PDF."""
        ...
