class EmbeddingError(Exception):
    """Base exception for embedding failures."""


class EmbeddingModelLoadError(EmbeddingError):
    """Raised when an embedding model cannot be loaded."""


class EmbeddingGenerationError(EmbeddingError):
    """Raised when embeddings cannot be generated."""
