from collections.abc import Sequence
from typing import Protocol

from .result import RetrievalResult


class Reranker(Protocol):
    """Protocol for optional second-pass reranking."""

    def rerank(
        self,
        query: str,
        candidates: Sequence[RetrievalResult],
    ) -> tuple[RetrievalResult, ...]:
        ...
