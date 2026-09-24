from collections.abc import Sequence

from .result import RetrievalResult
from .reranker import Reranker


class IdentityReranker(Reranker):
    """No-op reranker useful as the default and in tests."""

    def rerank(
        self,
        query: str,
        candidates: Sequence[RetrievalResult],
    ) -> tuple[RetrievalResult, ...]:
        return tuple(candidates)
