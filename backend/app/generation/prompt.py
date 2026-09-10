from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Prompt:
    system: str | None
    user: str
