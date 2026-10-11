from dataclasses import dataclass

from app.retrieval import RetrievalResult


@dataclass(frozen=True, slots=True)
class GeneratedResponse:
    answer: str
    citations: tuple[RetrievalResult, ...]
