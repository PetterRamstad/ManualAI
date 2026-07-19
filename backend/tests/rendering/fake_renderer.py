from pathlib import Path

from PIL import Image

from app.rendering.models import RenderedPage


class FakePDFRenderer:
    """Test implementation of PDFRenderer."""

    def __init__(
        self,
        pages: tuple[RenderedPage, ...] | None = None,
        exception: Exception | None = None,
    ) -> None:
        self._pages = pages or (
            RenderedPage(
                page_number=1,
                image=Image.new("RGB", (10, 10)),
            ),
        )

        self._exception = exception

    def render(
        self,
        pdf_path: Path,
    ) -> tuple[RenderedPage, ...]:
        if self._exception:
            raise self._exception

        return self._pages