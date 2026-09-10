from dataclasses import dataclass

from app.processing.chunking import DocumentChunk


@dataclass(frozen=True, slots=True)
class SimilaritySearchResult:
    """Represents a similarity search match."""

    chunk: DocumentChunk
    similarity_score: float
