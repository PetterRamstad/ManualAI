from typing import Protocol

from app.generation.prompt import Prompt
from app.retrieval import RetrievalResult


class PromptBuilder(Protocol):
    def build(
        self,
        *,
        query: str,
        retrieval_results: tuple[RetrievalResult, ...],
    ) -> Prompt: ...
