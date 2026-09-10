from app.processing.chunking import DocumentChunk
from app.processing.embedding import DocumentEmbedding


class FakeEmbeddingRetrievalService:
    """Fake implementation of the embedding retrieval service."""

    def __init__(
        self,
        embeddings: tuple[tuple[DocumentChunk, DocumentEmbedding], ...] = (),
    ) -> None:
        self._embeddings = tuple(embeddings)

    def list(
        self,
        model_name=None,
    ) -> tuple[tuple[DocumentChunk, DocumentEmbedding], ...]:
        return self._embeddings
