from app.rag.configuration import RAGConfiguration
from app.rag.models import RAGRequest, RAGResponse
from app.rag.pipeline import RAGPipeline


class FakeRAGPipeline(RAGPipeline):
    def __init__(
        self,
        response: RAGResponse | None = None,
        exception: Exception | None = None,
        configuration: RAGConfiguration | None = None,
    ) -> None:
        self._response = response
        self._exception = exception
        self._configuration = configuration or RAGConfiguration()

        self.requests: list[RAGRequest] = []

    @property
    def configuration(self) -> RAGConfiguration:
        return self._configuration

    def run(
        self,
        request: RAGRequest,
    ) -> RAGResponse:
        self.requests.append(request)

        if self._exception is not None:
            raise self._exception

        if self._response is None:
            raise AssertionError("FakeRAGPipeline has no configured response.")

        return self._response
