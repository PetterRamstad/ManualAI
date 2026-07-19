from pathlib import Path
from typing import Protocol

from app.extraction.models import ExtractionResult

from .configuration import SimpleChunkerConfiguration
from .models import DocumentChunk


class Chunker(Protocol):
    """Protocol implemented by all chunkers."""

    @property
    def configuration(
        self,
    ) -> SimpleChunkerConfiguration:
        """Returns the chunker configuration."""

    def chunk(
        self,
        document: Path,
        extraction: ExtractionResult,
    ) -> tuple[DocumentChunk, ...]:
        """Splits an extracted document into chunks."""