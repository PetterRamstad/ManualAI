from app.processing.embedding import (
    QueryEmbeddingEngine,
)

from .configuration import RetrieverConfiguration
from .protocol import Retriever
from .similarity_search_result import SimilaritySearchResult
from .similarity_searcher import SimilaritySearcher


class SimpleRetriever(Retriever):
    """Default implementation of the Retriever protocol."""

    def __init__(
        self,
        embedder: QueryEmbeddingEngine,
        searcher: SimilaritySearcher,
        configuration: RetrieverConfiguration | None = None,
    ) -> None:
        self._embedder = embedder
        self._searcher = searcher
        self._configuration = (
            configuration if configuration is not None else RetrieverConfiguration()
        )

    @property
    def configuration(self) -> RetrieverConfiguration:
        """Return the retriever configuration."""
        return self._configuration

    def retrieve(
        self,
        query: str,
        limit: int | None = None,
    ) -> tuple[SimilaritySearchResult, ...]:
        """Retrieve the most relevant chunks for a query."""

        query_embedding = self._embedder.embed(query)

        return self._searcher.search(
            query_embedding=query_embedding,
            limit=(limit if limit is not None else self.configuration.default_limit),
        )
