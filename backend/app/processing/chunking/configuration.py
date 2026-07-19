from dataclasses import dataclass


@dataclass(frozen=True)
class SimpleChunkerConfiguration:
    """Configuration for the SimpleChunker."""

    chunk_size: int = 1000
    overlap: int = 100