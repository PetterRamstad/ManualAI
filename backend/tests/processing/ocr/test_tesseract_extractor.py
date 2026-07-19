from pathlib import Path

import pytest

from app.processing.ocr import (
    OCRExtractionError,
    TesseractEngineConfiguration,
    TesseractOCRExtractor,
)
from tests.processing.ocr.fake_tesseract_engine import (
    FakeTesseractEngine,
)
from tests.rendering.fake_renderer import FakePDFRenderer


def test_default_configuration() -> None:
    extractor = TesseractOCRExtractor(
        renderer=FakePDFRenderer(),
        engine=FakeTesseractEngine(),
    )

    assert extractor.configuration == TesseractEngineConfiguration()


def test_configuration_is_immutable() -> None:
    configuration = TesseractEngineConfiguration()

    with pytest.raises(AttributeError):
        configuration.language = "nor"


def test_extract_returns_extraction_result() -> None:
    extractor = TesseractOCRExtractor(
        renderer=FakePDFRenderer(),
        engine=FakeTesseractEngine(),
    )

    result = extractor.extract(Path("dummy.pdf"))

    assert len(result.pages) == 1
    assert result.pages[0].page_number == 1
    assert result.pages[0].text == "Fake OCR text"


def test_extract_wraps_engine_exception() -> None:
    extractor = TesseractOCRExtractor(
        renderer=FakePDFRenderer(),
        engine=FakeTesseractEngine(
            exception=RuntimeError("boom"),
        ),
    )

    with pytest.raises(OCRExtractionError):
        extractor.extract(Path("dummy.pdf"))