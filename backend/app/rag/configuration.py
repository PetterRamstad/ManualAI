from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RAGConfiguration:
    """Configuration for RAG orchestration."""

    default_top_k: int = 5
    default_candidate_k: int = 30
    default_score_threshold: float = 0.0
