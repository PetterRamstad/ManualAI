from typing import Protocol

from app.generation.generated_response import GeneratedResponse
from app.retrieval import SimilaritySearchResult


class ResponseGenerator(Protocol):
    def generate(
        self,
        *,
        query: str,
        retrieval_results: tuple[SimilaritySearchResult, ...],
    ) -> GeneratedResponse: ...
