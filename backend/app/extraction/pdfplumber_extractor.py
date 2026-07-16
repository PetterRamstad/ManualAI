from pathlib import Path

import pdfplumber

from app.extraction.errors import PDFExtractionError
from app.extraction.models import ExtractionPage, ExtractionResult


class PdfPlumberExtractor:
    def extract(self, file_path: Path) -> ExtractionResult:
        pages: list[ExtractionPage] = []

        try:
            with pdfplumber.open(file_path) as pdf:
                for page_number, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text() or ""

                    pages.append(
                        ExtractionPage(
                            page_number=page_number,
                            text=text,
                        )
                    )
        except Exception as exc:
            raise PDFExtractionError(
                f"Failed to extract PDF: {file_path.name}"
            ) from exc

        return ExtractionResult(pages=tuple(pages))
