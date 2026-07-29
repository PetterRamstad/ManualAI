from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RetrieverConfiguration:
    """Configuration for retrievers."""

    default_limit: int = 10
