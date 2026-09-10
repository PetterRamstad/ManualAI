from dataclasses import dataclass

from PIL import Image


@dataclass(frozen=True)
class RenderedPage:
    """A rendered PDF page."""

    page_number: int
    image: Image.Image
