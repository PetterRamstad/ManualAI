from app.generation import Prompt
from app.retrieval import SimilaritySearchResult
from tests.factories import create_prompt


class FakePromptBuilder:
    def __init__(
        self,
        prompt: Prompt | None = None,
    ) -> None:
        self.prompt = prompt or create_prompt()
        self.calls = []

    def build(
        self,
        *,
        query: str,
        retrieval_results: tuple[SimilaritySearchResult, ...],
    ) -> Prompt:
        self.calls.append((query, retrieval_results))
        return self.prompt
