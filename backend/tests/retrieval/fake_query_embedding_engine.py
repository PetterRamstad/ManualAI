from app.processing.embedding import (
    QueryEmbedding,
    QueryEmbeddingEngine,
    SentenceTransformerConfiguration,
)


class FakeQueryEmbeddingEngine(QueryEmbeddingEngine):
    """Fake implementation of the QueryEmbeddingEngine protocol."""

    def __init__(
        self,
        embedding: QueryEmbedding | None = None,
        exception: Exception | None = None,
    ) -> None:
        self._configuration = SentenceTransformerConfiguration()
        self._embedding = (
            embedding
            if embedding is not None
            else QueryEmbedding(
                model_name="fake-model",
                values=(0.1, 0.2, 0.3),
            )
        )
        self._exception = exception

        self.calls: list[str] = []

    @property
    def configuration(self) -> SentenceTransformerConfiguration:
        return self._configuration

    def embed(
        self,
        query: str,
    ) -> QueryEmbedding:
        self.calls.append(query)

        if self._exception is not None:
            raise self._exception

        return self._embedding
