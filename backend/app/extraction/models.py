from dataclasses import dataclass


@dataclass(frozen=True)
class ExtractionPage:
    page_number: int
    text: str


@dataclass(frozen=True)
class ExtractionResult:
    pages: tuple[ExtractionPage, ...]
