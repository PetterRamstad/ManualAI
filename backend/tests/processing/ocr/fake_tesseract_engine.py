from PIL.Image import Image

from app.processing.ocr import TesseractEngineConfiguration


class FakeTesseractEngine:
    """Fake implementation of TesseractEngine."""

    def __init__(
        self,
        text: str = "Fake OCR text",
        exception: Exception | None = None,
        configuration: TesseractEngineConfiguration | None = None,
    ) -> None:
        self._text = text
        self._exception = exception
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
        image: Image,
    ) -> str:
        if self._exception:
            raise self._exception

        return self._text