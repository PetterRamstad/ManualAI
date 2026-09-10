from pathlib import Path

from app.rendering.models import RenderedPage
from PIL import Image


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
                image=Image.new(
                    "RGB",
                    (10, 10),
                ),
            ),
        )

        self._exception = exception

        self.calls: list[Path] = []

    @property
    def call_count(self) -> int:
        return len(self.calls)

    def render(
        self,
        pdf_path: Path,
    ) -> tuple[RenderedPage, ...]:
        self.calls.append(pdf_path)

        if self._exception is not None:
            raise self._exception

        return self._pages
