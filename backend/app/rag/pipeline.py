from typing import Protocol

from app.rag.configuration import RAGConfiguration
from app.rag.models import RAGRequest, RAGResponse


class RAGPipeline(Protocol):
    @property
    def configuration(self) -> RAGConfiguration: ...

    def run(
        self,
        request: RAGRequest,
    ) -> RAGResponse: ...
