from typing import Protocol

from .configuration import SentenceTransformerConfiguration
from .query_embedding import QueryEmbedding


class QueryEmbeddingEngine(Protocol):
    """Protocol for query embedding engines."""

    @property
    def configuration(self) -> SentenceTransformerConfiguration:
        """Return the embedding engine configuration."""

    def embed(
        self,
        query: str,
    ) -> QueryEmbedding:
        """Generate an embedding for the supplied query."""
