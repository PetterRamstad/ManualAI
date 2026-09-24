from dataclasses import dataclass

from app.processing.chunking import DocumentChunk

from .result import RetrievalResult


@dataclass(frozen=True, slots=True)
class SimilaritySearchResult:
    """Represents a similarity search match.

    Kept as the low-level search result type. RAG-facing code should use
    `RetrievalResult`.
    """

    chunk: DocumentChunk
    similarity_score: float

    def to_retrieval_result(
        self,
        rank: int,
        source: str = "dense",
    ) -> RetrievalResult:
        return RetrievalResult(
            chunk=self.chunk,
            retrieval_score=self.similarity_score,
            rank=rank,
            source=source,
        )
