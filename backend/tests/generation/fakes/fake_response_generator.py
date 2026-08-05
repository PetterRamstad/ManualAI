from app.generation import GeneratedResponse
from app.retrieval import SimilaritySearchResult


class FakeResponseGenerator:
    def __init__(
        self,
        response: GeneratedResponse,
    ) -> None:
        self.response = response
        self.calls = []

    def generate(
        self,
        *,
        query: str,
        retrieval_results: tuple[SimilaritySearchResult, ...],
    ) -> GeneratedResponse:
        self.calls.append((query, retrieval_results))
        return self.response
