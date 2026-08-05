from app.generation import (
    GenerationConfiguration,
    Prompt,
)
from app.retrieval import SimilaritySearchResult


class DefaultPromptBuilder:
    def __init__(
        self,
        configuration: GenerationConfiguration | None = None,
    ) -> None:
        self._configuration = (
            configuration if configuration is not None else GenerationConfiguration()
        )

    @property
    def configuration(self) -> GenerationConfiguration:
        return self._configuration

    def build(
        self,
        *,
        query: str,
        retrieval_results: tuple[SimilaritySearchResult, ...],
    ) -> Prompt:
        context = "\n\n".join(result.chunk.text for result in retrieval_results)

        user = f"Context:\n{context}\n\nQuestion:\n{query}"

        return Prompt(
            system=self.configuration.system_prompt,
            user=user,
        )
