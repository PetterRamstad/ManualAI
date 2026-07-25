from pathlib import Path

import pytest
from app.rendering import (
    PDFRenderingError,
    PyMuPDFRenderer,
)


def test_default_configuration() -> None:
    renderer = PyMuPDFRenderer()

    assert renderer.configuration.dpi == 300


def test_custom_configuration() -> None:
    from app.rendering import PyMuPDFRendererConfiguration

    configuration = PyMuPDFRendererConfiguration(
        dpi=200,
    )

    renderer = PyMuPDFRenderer(configuration)

    assert renderer.configuration == configuration


def test_configuration_is_immutable() -> None:
    from app.rendering import PyMuPDFRendererConfiguration

    configuration = PyMuPDFRendererConfiguration()

    with pytest.raises(AttributeError):
        configuration.dpi = 200


def test_render_invalid_pdf() -> None:
    renderer = PyMuPDFRenderer()

    with pytest.raises(PDFRenderingError):
        renderer.render(Path("does_not_exist.pdf"))
