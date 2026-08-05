from app.generation import ResponseGenerator
from app.rag.configuration import RAGConfiguration
from app.rag.models import RAGRequest, RAGResponse
from app.rag.pipeline import RAGPipeline
from app.retrieval import Retriever


class DefaultRAGPipeline(RAGPipeline):
    def __init__(
        self,
        retriever: Retriever,
        response_generator: ResponseGenerator,
        configuration: RAGConfiguration | None = None,
    ) -> None:
        self._retriever = retriever
        self._response_generator = response_generator
        self._configuration = configuration or RAGConfiguration()

    @property
    def configuration(self) -> RAGConfiguration:
        return self._configuration

    def run(
        self,
        request: RAGRequest,
    ) -> RAGResponse:
        retrieval_results = self._retriever.retrieve(
            query=request.query,
        )

        generated_response = self._response_generator.generate(
            query=request.query,
            retrieval_results=retrieval_results,
        )

        return RAGResponse(
            generated_response=generated_response,
        )
