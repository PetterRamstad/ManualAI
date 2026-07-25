from typing import Protocol

from app.processing.chunking.models import DocumentChunk

from .configuration import SentenceTransformerConfiguration
from .models import Embedding


class EmbeddingEngine(Protocol):
    """Protocol for embedding engines."""

    @property
    def configuration(self) -> SentenceTransformerConfiguration:
        """Return the engine configuration."""

    def embed(
        self,
        chunks: tuple[DocumentChunk, ...],
    ) -> tuple[Embedding, ...]:
        """Generate embeddings for the supplied document chunks."""