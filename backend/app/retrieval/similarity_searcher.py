from typing import Protocol

from app.processing.embedding import QueryEmbedding

from .similarity_search_result import SimilaritySearchResult


class SimilaritySearcher(Protocol):
    """Protocol for semantic similarity search."""

    def search(
        self,
        query_embedding: QueryEmbedding,
        limit: int = 10,
    ) -> tuple[SimilaritySearchResult, ...]:
        """Return the most similar document embeddings."""
