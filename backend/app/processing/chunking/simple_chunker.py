from app.extraction.models import ExtractionResult

from .chunker import Chunker
from .configuration import SimpleChunkerConfiguration
from .models import DocumentChunk


class SimpleChunker(Chunker):
    """Simple fixed-size character chunker."""

    def __init__(
        self,
        configuration: SimpleChunkerConfiguration | None = None,
    ) -> None:
        self._configuration = (
            configuration
            if configuration is not None
            else SimpleChunkerConfiguration()
        )

    @property
    def configuration(self) -> SimpleChunkerConfiguration:
        return self._configuration

    def chunk(
        self,
        extraction: ExtractionResult,
    ) -> tuple[DocumentChunk, ...]:
        text_parts: list[str] = []
        page_ranges: list[tuple[int, int, int]] = []

        current_offset = 0

        for page in extraction.pages:
            start = current_offset
            text_parts.append(page.text)
            current_offset += len(page.text)
            end = current_offset

            page_ranges.append(
                (
                    page.page_number,
                    start,
                    end,
                )
            )

        full_text = "".join(text_parts)
        chunk_size = self.configuration.chunk_size
        overlap = self.configuration.overlap
        step = chunk_size - overlap

        if step <= 0: raise ValueError("chunk_size must be greater than overlap.")

        chunks: list[DocumentChunk] = []

        chunk_id = 0

        for start in range(0, len(full_text), step):
            end = min(start + chunk_size, len(full_text))

            if start >= end:
                break

            text = full_text[start:end]

            page_numbers = tuple(
                page_number
                for page_number, page_start, page_end in page_ranges
                if page_start < end and page_end > start
            )

            chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    text=text,
                    page_numbers=page_numbers,
                    start_offset=start,
                    end_offset=end,
                )
            )

            chunk_id += 1

            if end == len(full_text):
                break

        return tuple(chunks)