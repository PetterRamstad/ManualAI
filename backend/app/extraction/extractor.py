from pathlib import Path
from typing import Protocol

from app.extraction.models import ExtractionResult


class PDFExtractor(Protocol):
    def extract(self, file_path: Path) -> ExtractionResult: ...
