from dataclasses import dataclass
from pathlib import Path

import fitz
from PIL import Image

from app.rendering.exceptions import PDFRenderingError
from app.rendering.models import RenderedPage
from app.rendering.pdf_renderer import PDFRenderer


@dataclass(frozen=True)
class PyMuPDFRendererConfiguration:
    """Configuration for the PyMuPDF renderer."""

    dpi: int = 300


class PyMuPDFRenderer(PDFRenderer):
    """Render PDF pages using PyMuPDF."""

    def __init__(
        self,
        configuration: PyMuPDFRendererConfiguration | None = None,
    ) -> None:
        self._configuration = (
            configuration
            if configuration is not None
            else PyMuPDFRendererConfiguration()
        )

    @property
    def configuration(self) -> PyMuPDFRendererConfiguration:
        return self._configuration

    def render(
        self,
        pdf_path: Path,
    ) -> tuple[RenderedPage, ...]:
        """Render every page in a PDF document."""

        try:
            pages: list[RenderedPage] = []

            with fitz.open(pdf_path) as document:
                for index, page in enumerate(document):
                    pages.append(
                        RenderedPage(
                            page_number=index + 1,
                            image=self._render_page(page),
                        )
                    )

            return tuple(pages)

        except Exception as exc:
            raise PDFRenderingError(
                f"Failed to render PDF '{pdf_path}'."
            ) from exc

    def _render_page(
        self,
        page: fitz.Page,
    ) -> Image.Image:
        """Render a single PDF page."""

        zoom = self._configuration.dpi / 72
        matrix = fitz.Matrix(zoom, zoom)

        pixmap = page.get_pixmap(matrix=matrix)

        return Image.frombytes(
            "RGB",
            (pixmap.width, pixmap.height),
            pixmap.samples,
        )