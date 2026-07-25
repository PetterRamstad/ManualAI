from .configuration import SentenceTransformerConfiguration


class SentenceTransformerEmbeddingEngine:
    """Sentence Transformer implementation of the EmbeddingEngine protocol."""

    def __init__(
        self,
        configuration: SentenceTransformerConfiguration | None = None,
    ) -> None:
        self._configuration = (
            configuration
            or SentenceTransformerConfiguration()
        )

    @property
    def configuration(self) -> SentenceTransformerConfiguration:
        return self._configuration