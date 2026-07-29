from typing import Protocol

from .configuration import RetrieverConfiguration
from .similarity_search_result import SimilaritySearchResult


class Retriever(Protocol):
    """Protocol for semantic retrieval."""

    @property
    def configuration(self) -> RetrieverConfiguration: ...

    def retrieve(
        self,
        query: str,
        limit: int | None = None,
    ) -> tuple[SimilaritySearchResult, ...]: ...
