from dataclasses import dataclass

from app.retrieval.configuration import RetrieverConfiguration
from app.retrieval.protocol import Retriever
from app.retrieval.similarity_search_result import SimilaritySearchResult


@dataclass(frozen=True)
class RetrievalCall:
    query: str
    limit: int


class FakeRetriever(Retriever):
    """Fake implementation of the Retriever protocol."""

    def __init__(
        self,
        returned_results: tuple[SimilaritySearchResult, ...] = (),
        exception: Exception | None = None,
    ) -> None:
        self._configuration = RetrieverConfiguration()
        self._returned_results = tuple(returned_results)
        self._exception = exception

        self.calls: list[RetrievalCall] = []

    @property
    def configuration(self) -> RetrieverConfiguration:
        return self._configuration

    def retrieve(
        self,
        query: str,
        limit: int = 10,
    ) -> tuple[SimilaritySearchResult, ...]:
        self.calls.append((query, limit))

        if self._exception is not None:
            raise self._exception

        return self._returned_results
