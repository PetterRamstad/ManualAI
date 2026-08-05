from typing import Protocol

from app.generation.language_model_response import LanguageModelResponse
from app.generation.prompt import Prompt


class LanguageModel(Protocol):
    def generate(
        self,
        *,
        prompt: Prompt,
    ) -> LanguageModelResponse: ...
