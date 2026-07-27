from app.extraction.models import ExtractionResult
from app.processing.chunking import (
    DocumentChunk,
    SimpleChunkerConfiguration,
)


class FakeChunker:
    """Fake implementation of the Chunker protocol."""

    def __init__(
        self,
        chunks: tuple[DocumentChunk, ...] = (),
        exception: Exception | None = None,
        configuration: SimpleChunkerConfiguration | None = None,
    ) -> None:
        self._chunks = chunks
        self._exception = exception
        self._configuration = (
            configuration if configuration is not None else SimpleChunkerConfiguration()
        )

        self.calls: list[ExtractionResult] = []

    @property
    def configuration(self) -> SimpleChunkerConfiguration:
        return self._configuration

    @property
    def call_count(self) -> int:
        return len(self.calls)

    @property
    def chunks(self) -> tuple[DocumentChunk, ...]:
        return self._chunks

    def chunk(
        self,
        extraction: ExtractionResult,
    ) -> tuple[DocumentChunk, ...]:
        self.calls.append(extraction)

        if self._exception is not None:
            raise self._exception

        return self._chunks
