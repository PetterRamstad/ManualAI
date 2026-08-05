from app.generation import GeneratedResponse
from app.retrieval import SimilaritySearchResult


class FakeResponseGenerator:
    def __init__(
        self,
        response: GeneratedResponse,
        exception: Exception | None = None,
    ) -> None:
        self.response = response
        self.exception = exception
        self.calls = []

    def generate(
        self,
        *,
        query: str,
        retrieval_results: tuple[SimilaritySearchResult, ...],
    ) -> GeneratedResponse:
        self.calls.append((query, retrieval_results))

        if self.exception is not None:
            raise self.exception

        return self.response
