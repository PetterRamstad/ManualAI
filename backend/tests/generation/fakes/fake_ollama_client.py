from app.generation import Prompt
from app.generation.language_model_response import (
    LanguageModelResponse,
)


class FakeOllamaClient:
    def __init__(
        self,
        response: LanguageModelResponse | None = None,
    ) -> None:
        self.response = response or LanguageModelResponse(
            text="Generated response",
            model_name="llama3.1:8b",
        )

        self.calls = []

    def generate(
        self,
        *,
        prompt: Prompt,
    ) -> LanguageModelResponse:
        self.calls.append(prompt)
        return self.response
