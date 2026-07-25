from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class Embedding:
    """Semantic vector representation of a DocumentChunk."""

    chunk_id: int
    model_name: str
    vector: tuple[float, ...]