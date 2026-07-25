from pathlib import Path

from app.extraction.models import (
    ExtractionPage,
    ExtractionResult,
)


class FakeOCRExtractor:
    """Test implementation of OCRExtractor."""

    def __init__(
        self,
        result: ExtractionResult | None = None,
        exception: Exception | None = None,
    ) -> None:
        self._result = result or ExtractionResult(
            pages=(
                ExtractionPage(
                    page_number=1,
                    text="Fake OCR text",
                ),
            ),
        )

        self._exception = exception

        self.calls: list[Path] = []

    @property
    def call_count(self) -> int:
        return len(self.calls)

    def extract(
        self,
        pdf_path: Path,
    ) -> ExtractionResult:
        self.calls.append(pdf_path)

        if self._exception is not None:
            raise self._exception

        return self._result
