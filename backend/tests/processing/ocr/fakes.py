from pathlib import Path

from app.extraction.models import ExtractionPage, ExtractionResult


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

    def extract(self, pdf_path: Path) -> ExtractionResult:
        if self._exception:
            raise self._exception

        return self._result
