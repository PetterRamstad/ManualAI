from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OllamaConfiguration:
    model_name: str = "llama3.1:8b"

    host: str = "http://localhost:11434"

    timeout: float = 60.0
