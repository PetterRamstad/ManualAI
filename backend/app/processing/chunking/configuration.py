from dataclasses import dataclass


@dataclass(frozen=True)
class SimpleChunkerConfiguration:
    """Configuration for the SimpleChunker."""

    chunk_size: int = 1000
    overlap: int = 100

    def __post_init__(self) -> None:
        if self.chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero.")

        if self.overlap < 0:
            raise ValueError("overlap cannot be negative.")

        if self.overlap >= self.chunk_size:
            raise ValueError(
                "overlap must be smaller than chunk_size."
            )