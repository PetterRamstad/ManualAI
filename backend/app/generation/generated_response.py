from dataclasses import dataclass

from app.retrieval import SimilaritySearchResult


@dataclass(frozen=True, slots=True)
class GeneratedResponse:
    answer: str
    citations: tuple[SimilaritySearchResult, ...]
