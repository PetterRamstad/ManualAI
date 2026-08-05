from dataclasses import dataclass

from app.generation.generated_response import GeneratedResponse


@dataclass(frozen=True)
class RAGRequest:
    query: str


@dataclass(frozen=True)
class RAGResponse:
    generated_response: GeneratedResponse
