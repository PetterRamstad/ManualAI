from collections.abc import Sequence
from typing import Protocol

from app.processing.chunking import DocumentChunk

from .configuration import SentenceTransformerConfiguration
from .models import DocumentEmbedding


class EmbeddingEngine(Protocol):
    """Protocol for embedding engines."""

    @property
    def configuration(self) -> SentenceTransformerConfiguration:
        """Return the engine configuration."""

    def embed(
        self,
        chunks: Sequence[DocumentChunk],
    ) -> tuple[DocumentEmbedding, ...]:
        """Generate embeddings for the supplied document chunks."""
