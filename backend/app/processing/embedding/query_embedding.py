from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class QueryEmbedding:
    """Semantic value representation of a query."""

    model_name: str
    values: tuple[float, ...]
