from collections.abc import Callable
from pathlib import Path

import pytest
from app.extraction.errors import PDFExtractionError
from app.extraction.models import ExtractionPage, ExtractionResult
from app.extraction.pdfplumber_extractor import PdfPlumberExtractor
from reportlab.pdfgen import canvas


@pytest.fixture
def pdf_factory(tmp_path: Path) -> Callable[[list[str]], Path]:
    def create_pdf(pages: list[str]) -> Path:
        pdf_path = tmp_path / "test.pdf"
        pdf = canvas.Canvas(str(pdf_path))

        for text in pages:
            if text:
                pdf.drawString(72, 720, text)

            pdf.showPage()

        pdf.save()

        return pdf_path

    return create_pdf


def test_extracts_single_page_pdf(
    pdf_factory: Callable[[list[str]], Path],
) -> None:
    pdf_path = pdf_factory(["Manual content"])
    extractor = PdfPlumberExtractor()

    result = extractor.extract(pdf_path)

    assert result == ExtractionResult(
        pages=(
            ExtractionPage(
                page_number=1,
                text="Manual content",
            ),
        )
    )


def test_extracts_multi_page_pdf(
    pdf_factory: Callable[[list[str]], Path],
) -> None:
    pdf_path = pdf_factory(
        [
            "First page",
            "Second page",
            "Third page",
        ]
    )
    extractor = PdfPlumberExtractor()

    result = extractor.extract(pdf_path)

    assert result == ExtractionResult(
        pages=(
            ExtractionPage(
                page_number=1,
                text="First page",
            ),
            ExtractionPage(
                page_number=2,
                text="Second page",
            ),
            ExtractionPage(
                page_number=3,
                text="Third page",
            ),
        )
    )


def test_preserves_empty_page(
    pdf_factory: Callable[[list[str]], Path],
) -> None:
    pdf_path = pdf_factory(
        [
            "First page",
            "",
            "Third page",
        ]
    )
    extractor = PdfPlumberExtractor()

    result = extractor.extract(pdf_path)

    assert result == ExtractionResult(
        pages=(
            ExtractionPage(
                page_number=1,
                text="First page",
            ),
            ExtractionPage(
                page_number=2,
                text="",
            ),
            ExtractionPage(
                page_number=3,
                text="Third page",
            ),
        )
    )


def test_invalid_pdf_raises_pdf_extraction_error(
    tmp_path: Path,
) -> None:
    pdf_path = tmp_path / "invalid.pdf"
    pdf_path.write_bytes(b"This is not a valid PDF")

    extractor = PdfPlumberExtractor()

    with pytest.raises(
        PDFExtractionError,
        match="Failed to extract PDF: invalid.pdf",
    ):
        extractor.extract(pdf_path)
