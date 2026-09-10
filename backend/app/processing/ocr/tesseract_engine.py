from dataclasses import dataclass
from pathlib import Path

import pytesseract
from PIL import Image

from app.processing.ocr.ocr_engine import OCREngine


@dataclass(frozen=True)
class TesseractEngineConfiguration:
    """Configuration for the Tesseract OCR engine."""

    language: str = "eng"
    executable_path: Path | None = None


class TesseractEngine(OCREngine):
    """Wrapper around the pytesseract library."""

    def __init__(
        self,
        configuration: TesseractEngineConfiguration | None = None,
    ) -> None:
        self._configuration = (
            configuration
            if configuration is not None
            else TesseractEngineConfiguration()
        )

    @property
    def configuration(self) -> TesseractEngineConfiguration:
        return self._configuration

    def extract_text(
        self,
        image: Image.Image,
    ) -> str:
        """Extract text from an image."""

        self._configure()

        return pytesseract.image_to_string(
            image,
            lang=self._configuration.language,
        )

    def _configure(self) -> None:
        """Configure the Tesseract executable."""

        if self._configuration.executable_path is not None:
            pytesseract.pytesseract.tesseract_cmd = str(
                self._configuration.executable_path
            )
