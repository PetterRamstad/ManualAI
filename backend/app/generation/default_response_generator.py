from app.generation import (
    GeneratedResponse,
    LanguageModel,
    PromptBuilder,
    ResponseGenerator,
)
from app.retrieval import SimilaritySearchResult


class DefaultResponseGenerator(ResponseGenerator):
    def __init__(
        self,
        prompt_builder: PromptBuilder,
        language_model: LanguageModel,
    ) -> None:
        self._prompt_builder = prompt_builder
        self._language_model = language_model

    @property
    def prompt_builder(self) -> PromptBuilder:
        return self._prompt_builder

    @property
    def language_model(self) -> LanguageModel:
        return self._language_model

    def generate(
        self,
        *,
        query: str,
        retrieval_results: tuple[SimilaritySearchResult, ...],
    ) -> GeneratedResponse:
        prompt = self.prompt_builder.build(
            query=query,
            retrieval_results=retrieval_results,
        )

        response = self.language_model.generate(
            prompt=prompt,
        )

        return GeneratedResponse(
            answer=response.text,
            citations=retrieval_results,
        )
