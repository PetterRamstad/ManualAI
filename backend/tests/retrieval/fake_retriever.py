from dataclasses import dataclass

from app.retrieval import RetrievalRequest, RetrievalResult
from app.retrieval.configuration import RetrieverConfiguration
from app.retrieval.protocol import Retriever


@dataclass(frozen=True)
class RetrievalCall:
    request: RetrievalRequest


class FakeRetriever(Retriever):
    """Fake implementation of the Retriever protocol."""

    def __init__(
        self,
        returned_results: tuple[RetrievalResult, ...] = (),
        exception: Exception | None = None,
    ) -> None:
        self._configuration = RetrieverConfiguration()
        self._returned_results = tuple(returned_results)
        self._exception = exception
        self.calls: list[RetrievalCall] = []

    @property
    def configuration(self) -> RetrieverConfiguration:
        return self._configuration

    def retrieve(self, request: RetrievalRequest) -> tuple[RetrievalResult, ...]:
        self.calls.append(RetrievalCall(request=request))
        if self._exception is not None:
            raise self._exception
        return self._returned_results
