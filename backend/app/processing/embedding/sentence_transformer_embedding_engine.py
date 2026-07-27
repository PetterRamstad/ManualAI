from sentence_transformers import SentenceTransformer

from app.processing.chunking import DocumentChunk
from app.processing.embedding.embedding_engine import EmbeddingEngine

from .configuration import SentenceTransformerConfiguration
from .exceptions import (
    EmbeddingGenerationError,
    EmbeddingModelLoadError,
)
from .models import DocumentEmbedding


class SentenceTransformerEmbeddingEngine(EmbeddingEngine):
    """Sentence Transformer implementation of the EmbeddingEngine protocol."""

    def __init__(
        self,
        configuration: SentenceTransformerConfiguration | None = None,
    ) -> None:
        self._configuration = (
            configuration
            if configuration is not None
            else SentenceTransformerConfiguration()
        )

        self._model: SentenceTransformer | None = None

    @property
    def configuration(self) -> SentenceTransformerConfiguration:
        return self._configuration

    @property
    def model(self) -> SentenceTransformer:
        """Lazily load the SentenceTransformer model."""

        if self._model is None:
            try:
                self._model = SentenceTransformer(
                    self._configuration.model_name,
                    device=self._configuration.device,
                )
            except Exception as exc:
                raise EmbeddingModelLoadError(
                    f"Failed to load model '{self._configuration.model_name}'."
                ) from exc

        return self._model

    def embed(
        self,
        chunks: tuple[DocumentChunk, ...],
    ) -> tuple[DocumentEmbedding, ...]:
        """Generate embeddings for document chunks."""

        if not chunks:
            return ()

        texts = tuple(chunk.text for chunk in chunks)

        try:
            vectors = self.model.encode(
                texts,
                batch_size=self._configuration.batch_size,
                normalize_embeddings=self._configuration.normalize_embeddings,
                convert_to_numpy=False,
            )

        except Exception as exc:
            raise EmbeddingGenerationError("Failed to generate embeddings.") from exc

        return tuple(
            DocumentEmbedding(
                chunk_id=chunk.chunk_id,
                model_name=self._configuration.model_name,
                values=tuple(float(v) for v in vector),
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        )
