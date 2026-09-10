from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DocumentEmbedding:
    """Semantic value representation of a DocumentChunk."""

    chunk_id: int
    model_name: str
    values: tuple[float, ...]
