from app.processing.chunking import DocumentChunk
from app.processing.embedding import (
    DocumentEmbedding,
    EmbeddingEngine,
    SentenceTransformerConfiguration,
)


class FakeEmbeddingEngine(EmbeddingEngine):
    """Fake embedding engine used by unit tests."""

    def __init__(
        self,
        embeddings: tuple[DocumentEmbedding, ...] = (),
        exception: Exception | None = None,
        configuration: SentenceTransformerConfiguration | None = None,
    ) -> None:
        self._embeddings = embeddings
        self._exception = exception
        self._configuration = (
            configuration
            if configuration is not None
            else SentenceTransformerConfiguration()
        )

        self.calls: list[tuple[DocumentChunk, ...]] = []

    @property
    def configuration(self) -> SentenceTransformerConfiguration:
        return self._configuration

    @property
    def call_count(self) -> int:
        return len(self.calls)

    def embed(
        self,
        chunks: tuple[DocumentChunk, ...],
    ) -> tuple[DocumentEmbedding, ...]:
        self.calls.append(chunks)

        if self._exception is not None:
            raise self._exception

        return self._embeddings
