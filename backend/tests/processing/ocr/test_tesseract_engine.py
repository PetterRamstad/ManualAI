from pathlib import Path

import pytest
from PIL import Image

from app.processing.ocr import (
    TesseractEngine,
    TesseractEngineConfiguration,
)


def test_default_configuration() -> None:
    engine = TesseractEngine()

    assert engine.configuration == TesseractEngineConfiguration()


def test_custom_configuration() -> None:
    configuration = TesseractEngineConfiguration(
        language="nor",
        executable_path=Path("C:/Program Files/Tesseract-OCR/tesseract.exe"),
    )

    engine = TesseractEngine(configuration)

    assert engine.configuration == configuration


def test_configuration_is_immutable() -> None:
    configuration = TesseractEngineConfiguration()

    with pytest.raises(AttributeError):
        configuration.language = "nor"


def test_extract_text_requires_tesseract() -> None:
    engine = TesseractEngine()

    image = Image.new("RGB", (10, 10))

    with pytest.raises(Exception):
        engine.extract_text(image)