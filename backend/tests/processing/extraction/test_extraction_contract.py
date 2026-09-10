from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest
from app.extraction.extractor import PDFExtractor
from app.extraction.models import ExtractionPage, ExtractionResult


class FakePDFExtractor:
    def extract(self, file_path: Path) -> ExtractionResult:
        return ExtractionResult(
            pages=(
                ExtractionPage(
                    page_number=1,
                    text=file_path.name,
                ),
            )
        )


def test_extraction_page_is_immutable() -> None:
    page = ExtractionPage(
        page_number=1,
        text="Manual content",
    )

    with pytest.raises(FrozenInstanceError):
        page.text = "Changed"


def test_extraction_result_allows_empty_pages() -> None:
    result = ExtractionResult(pages=())

    assert result.pages == ()


def test_extraction_result_is_immutable() -> None:
    page = ExtractionPage(
        page_number=1,
        text="Manual content",
    )
    result = ExtractionResult(pages=())

    with pytest.raises(FrozenInstanceError):
        result.pages = (page,)


def test_structurally_compatible_extractor_returns_extraction_result(
    tmp_path: Path,
) -> None:
    extractor: PDFExtractor = FakePDFExtractor()
    file_path = tmp_path / "manual.pdf"

    result = extractor.extract(file_path)

    assert result == ExtractionResult(
        pages=(
            ExtractionPage(
                page_number=1,
                text="manual.pdf",
            ),
        )
    )
