from dataclasses import dataclass

from app.processing.chunking import DocumentChunk


@dataclass(frozen=True, slots=True)
class RetrievalResult:
    """A retrieval match with ranking metadata."""

    chunk: DocumentChunk
    retrieval_score: float
    rank: int
    source: str = "dense"
