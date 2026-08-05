from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GenerationConfiguration:
    system_prompt: str = (
        "You are a helpful assistant. "
        "Answer only using the supplied context. "
        "If the answer cannot be found, say that you do not know."
    )

    include_citations: bool = True

    temperature: float = 0.0

    max_tokens: int | None = None
