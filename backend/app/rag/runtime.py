from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.generation import ResponseGenerator
from app.processing.embedding import QueryEmbeddingEngine
from app.retrieval import (
    CosineSimilaritySearcher,
    IdentityReranker,
    Retriever,
    SimpleRetriever,
)
from app.services.embedding_retrieval_service import EmbeddingRetrievalService

from .configuration import RAGConfiguration
from .default_rag_pipeline import DefaultRAGPipeline
from .pipeline import RAGPipeline


class RAGRuntime:
    def __init__(
        self,
        embedding_engine: QueryEmbeddingEngine,
        response_generator: ResponseGenerator,
        rag_configuration: RAGConfiguration | None = None,
    ) -> None:
        self._embedding_engine = embedding_engine
        self._response_generator = response_generator
        settings = get_settings()
        self._rag_configuration = rag_configuration or RAGConfiguration(
            default_top_k=settings.retrieval_default_limit,
            default_candidate_k=max(
                settings.retrieval_candidate_limit,
                settings.retrieval_default_limit,
            ),
            default_score_threshold=settings.retrieval_score_threshold,
        )

    @property
    def embedding_engine(self) -> QueryEmbeddingEngine:
        return self._embedding_engine

    @property
    def response_generator(self) -> ResponseGenerator:
        return self._response_generator

    @property
    def configuration(self) -> RAGConfiguration:
        return self._rag_configuration

    def create_pipeline(
        self,
        db: Session,
    ) -> RAGPipeline:
        retrieval_service = EmbeddingRetrievalService(db=db)
        similarity_searcher = CosineSimilaritySearcher(
            retrieval_service=retrieval_service,
        )

        retriever: Retriever = SimpleRetriever(
            embedder=self.embedding_engine,
            searcher=similarity_searcher,
            reranker=IdentityReranker(),
        )

        return DefaultRAGPipeline(
            retriever=retriever,
            response_generator=self.response_generator,
            configuration=self.configuration,
        )
