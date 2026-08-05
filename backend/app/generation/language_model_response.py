from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class LanguageModelResponse:
    text: str
    model_name: str | None = None
