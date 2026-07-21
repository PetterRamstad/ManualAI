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
            configuration
            if configuration is not None
            else SimpleChunkerConfiguration()
        )

    @property
    def configuration(self) -> SimpleChunkerConfiguration:
        return self._configuration

    def chunk(
        self,
        extraction,
    ) -> tuple[DocumentChunk, ...]:
        if self._exception is not None:
            raise self._exception

        return self._chunks