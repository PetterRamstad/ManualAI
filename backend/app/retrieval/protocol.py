from typing import Protocol

from .configuration import RetrieverConfiguration
from .request import RetrievalRequest
from .result import RetrievalResult


class Retriever(Protocol):
    """Protocol for semantic retrieval."""

    @property
    def configuration(self) -> RetrieverConfiguration: ...

    def retrieve(
        self,
        request: RetrievalRequest,
    ) -> tuple[RetrievalResult, ...]: ...
