from app.generation import ResponseGenerator
from app.rag.configuration import RAGConfiguration
from app.rag.models import RAGRequest, RAGResponse
from app.rag.pipeline import RAGPipeline
from app.retrieval import RetrievalRequest, Retriever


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
        retrieval_request = RetrievalRequest(
            query=request.query,
            top_k=request.top_k or self._configuration.default_top_k,
            candidate_k=max(
                request.candidate_k or self._configuration.default_candidate_k,
                request.top_k or self._configuration.default_top_k,
            ),
            score_threshold=(
                request.score_threshold
                if request.score_threshold is not None
                else self._configuration.default_score_threshold
            ),
        )

        retrieval_results = self._retriever.retrieve(retrieval_request)

        generated_response = self._response_generator.generate(
            query=request.query,
            retrieval_results=retrieval_results,
        )

        return RAGResponse(
            generated_response=generated_response,
        )
