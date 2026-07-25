from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SentenceTransformerConfiguration:
    """Configuration for the SentenceTransformer embedding engine."""

    model_name: str = "intfloat/multilingual-e5-small"
    device: str = "cpu"
    batch_size: int = 32
    normalize_embeddings: bool = True
