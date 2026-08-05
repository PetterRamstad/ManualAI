from pathlib import Path

from app.extraction.models import ExtractionPage, ExtractionResult
from app.processing.ocr.exceptions import OCRExtractionError
from app.processing.ocr.ocr_engine import OCREngine
from app.processing.ocr.ocr_extractor import OCRExtractor
from app.rendering.pdf_renderer import PDFRenderer

from .tesseract_engine import TesseractEngineConfiguration


class TesseractOCRExtractor(OCRExtractor):
    """Extract text from scanned PDF documents using Tesseract."""

    def __init__(
        self,
        renderer: PDFRenderer,
        engine: OCREngine,
    ) -> None:
        self._renderer = renderer
        self._engine = engine

    @property
    def configuration(self) -> TesseractEngineConfiguration:
        return self._engine.configuration

    def extract(
        self,
        pdf_path: Path,
    ) -> ExtractionResult:
        """Extract text from a scanned PDF."""

        try:
            rendered_pages = self._renderer.render(pdf_path)

            pages = [
                ExtractionPage(
                    page_number=page.page_number,
                    text=self._engine.extract_text(page.image),
                )
                for page in rendered_pages
            ]

            return ExtractionResult(
                pages=tuple(pages),
            )

        except Exception as exc:
            raise OCRExtractionError(f"Failed to OCR '{pdf_path}'.") from exc
