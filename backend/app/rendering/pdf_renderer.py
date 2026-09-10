from pathlib import Path
from typing import Protocol

from app.rendering.models import RenderedPage


class PDFRenderer(Protocol):
    """Render PDF pages into images."""

    def render(
        self,
        pdf_path: Path,
    ) -> tuple[RenderedPage, ...]:
        """Render every page in a PDF document."""
        ...
