from pathlib import Path

import pytest
from app.extraction.models import ExtractionPage, ExtractionResult
from app.processing.ocr import OCRExtractionError
from fakes import FakeOCRExtractor


def test_extract_returns_extraction_result() -> None:
    extractor = FakeOCRExtractor()

    result = extractor.extract(Path("dummy.pdf"))

    assert isinstance(result, ExtractionResult)


def test_extract_supports_empty_result() -> None:
    extractor = FakeOCRExtractor(result=ExtractionResult(pages=()))

    result = extractor.extract(Path("dummy.pdf"))

    assert result.pages == ()


def test_extract_preserves_page_order() -> None:
    extractor = FakeOCRExtractor(
        result=ExtractionResult(
            pages=(
                ExtractionPage(
                    page_number=1,
                    text="One",
                ),
                ExtractionPage(
                    page_number=2,
                    text="Two",
                ),
                ExtractionPage(
                    page_number=3,
                    text="Three",
                ),
            ),
        ),
    )

    result = extractor.extract(Path("dummy.pdf"))

    assert [page.page_number for page in result.pages] == [1, 2, 3]


def test_extract_raises_ocr_extraction_error() -> None:
    extractor = FakeOCRExtractor(
        exception=OCRExtractionError("OCR failed"),
    )

    with pytest.raises(OCRExtractionError):
        extractor.extract(Path("dummy.pdf"))
