from app.rag.pipeline import RAGPipeline
from sqlalchemy.orm import Session


class FakeRAGRuntime:
    def __init__(
        self,
        pipeline: RAGPipeline,
    ) -> None:
        self._pipeline = pipeline

    def create_pipeline(
        self,
        db: Session,
    ) -> RAGPipeline:
        return self._pipeline