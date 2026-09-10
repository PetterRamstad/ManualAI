from app.generation import Prompt
from app.generation.language_model import LanguageModel
from app.generation.language_model_response import (
    LanguageModelResponse,
)
from app.generation.providers.ollama.client import (
    OllamaClient,
)
from app.generation.providers.ollama.configuration import (
    OllamaConfiguration,
)


class OllamaLanguageModel(LanguageModel):
    def __init__(
        self,
        configuration: OllamaConfiguration | None = None,
        client: OllamaClient | None = None,
    ) -> None:
        self._configuration = (
            configuration if configuration is not None else OllamaConfiguration()
        )

        self._client = client or OllamaClient(
            configuration=self._configuration,
        )

    @property
    def configuration(self) -> OllamaConfiguration:
        return self._configuration

    @property
    def client(self) -> OllamaClient:
        return self._client

    def generate(
        self,
        *,
        prompt: Prompt,
    ) -> LanguageModelResponse:
        return self.client.generate(
            prompt=prompt,
        )
