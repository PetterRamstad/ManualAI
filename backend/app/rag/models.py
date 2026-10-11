from dataclasses import dataclass

from app.generation.generated_response import GeneratedResponse


@dataclass(frozen=True)
class RAGRequest:
    query: str
    top_k: int | None = None
    candidate_k: int | None = None
    score_threshold: float | None = None


@dataclass(frozen=True)
class RAGResponse:
    generated_response: GeneratedResponse
