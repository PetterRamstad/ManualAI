from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentChunk:
    """Immutable chunk of extracted document text."""

    chunk_id: int
    text: str
    page_numbers: tuple[int, ...]
    start_offset: int
    end_offset: int
