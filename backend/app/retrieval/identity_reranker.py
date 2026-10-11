from collections.abc import Sequence

from .reranker import Reranker
from .result import RetrievalResult


class IdentityReranker(Reranker):
    """No-op reranker useful as the default and in tests."""

    def rerank(
        self,
        query: str,
        candidates: Sequence[RetrievalResult],
    ) -> tuple[RetrievalResult, ...]:
        return tuple(candidates)
