from app.processing.embedding import QueryEmbedding
from app.retrieval.similarity_search_result import SimilaritySearchResult
from app.retrieval.similarity_searcher import SimilaritySearcher


class FakeSimilaritySearcher(SimilaritySearcher):
    """Fake implementation of the SimilaritySearcher protocol."""

    def __init__(
        self,
        results: tuple[SimilaritySearchResult, ...] = (),
        exception: Exception | None = None,
    ) -> None:
        self._results = tuple(results)
        self._exception = exception

        self.calls: list[tuple[QueryEmbedding, int]] = []

    def search(
        self,
        query_embedding: QueryEmbedding,
        limit: int = 10,
    ) -> tuple[SimilaritySearchResult, ...]:
        self.calls.append((query_embedding, limit))

        if self._exception is not None:
            raise self._exception

        return self._results
