import httpx
from app.generation import Prompt
from app.generation.language_model_response import (
    LanguageModelResponse,
)
from app.generation.providers.ollama.configuration import (
    OllamaConfiguration,
)


class OllamaClient:
    def __init__(
        self,
        configuration: OllamaConfiguration,
        http_client: httpx.Client | None = None,
    ) -> None:
        self._configuration = configuration

        self._http_client = http_client or httpx.Client(
            base_url=configuration.host,
            timeout=configuration.timeout,
        )

    @property
    def configuration(self) -> OllamaConfiguration:
        return self._configuration

    @property
    def http_client(self) -> httpx.Client:
        return self._http_client

    def generate(
        self,
        *,
        prompt: Prompt,
    ) -> LanguageModelResponse:
        response = self.http_client.post(
            "/api/generate",
            json={
                "model": self.configuration.model_name,
                "system": prompt.system,
                "prompt": prompt.user,
                "stream": False,
            },
        )

        response.raise_for_status()

        data = response.json()

        return LanguageModelResponse(
            text=data["response"],
            model_name=data.get("model"),
        )
