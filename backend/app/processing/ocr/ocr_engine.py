from typing import Protocol

from PIL import Image


class OCREngine(Protocol):
    """Protocol for OCR engines."""

    @property
    def configuration(self) -> object:
        ...

    def extract_text(
        self,
        image: Image.Image,
    ) -> str:
        """Extract text from an image."""
        ...