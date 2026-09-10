from pathlib import Path
from unittest.mock import patch

import pytest
from app.processing.ocr import (
    TesseractEngine,
    TesseractEngineConfiguration,
)
from PIL import Image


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


def test_extract_text_propagates_tesseract_error() -> None:
    engine = TesseractEngine()

    image = Image.new("RGB", (10, 10))

    with patch(
        "app.processing.ocr.tesseract_engine.pytesseract.image_to_string",
        side_effect=RuntimeError("OCR failed"),
    ):
        with pytest.raises(RuntimeError, match="OCR failed"):
            engine.extract_text(image)


def test_extract_text_calls_pytesseract() -> None:
    engine = TesseractEngine()

    image = Image.new("RGB", (10, 10))

    with patch(
        "app.processing.ocr.tesseract_engine.pytesseract.image_to_string",
        return_value="Hello ManualAI",
    ) as image_to_string:
        result = engine.extract_text(image)

    image_to_string.assert_called_once_with(
        image,
        lang="eng",
    )

    assert result == "Hello ManualAI"
