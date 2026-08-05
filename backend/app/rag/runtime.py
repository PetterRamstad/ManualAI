from sqlalchemy.orm import Session

from app.generation import ResponseGenerator
from app.processing.embedding import QueryEmbeddingEngine
from app.retrieval import (
    Retriever,
)
from app.retrieval.cosine_similarity_searcher import CosineSimilaritySearcher
from app.retrieval.simple_retriever import SimpleRetriever
from app.services.embedding_retrieval_service import (
    EmbeddingRetrievalService,
)

from .default_rag_pipeline import DefaultRAGPipeline
from .pipeline import RAGPipeline


class RAGRuntime:
    def __init__(
        self,
        embedding_engine: QueryEmbeddingEngine,
        response_generator: ResponseGenerator,
    ) -> None:
        self._embedding_engine = embedding_engine
        self._response_generator = response_generator

    @property
    def embedding_engine(
        self,
    ) -> QueryEmbeddingEngine:
        return self._embedding_engine

    @property
    def response_generator(
        self,
    ) -> ResponseGenerator:
        return self._response_generator

    def create_pipeline(
        self,
        db: Session,
    ) -> RAGPipeline:
        retrieval_service = EmbeddingRetrievalService(
            db=db,
        )

        similarity_searcher = CosineSimilaritySearcher(
            retrieval_service=retrieval_service,
        )

        retriever: Retriever = SimpleRetriever(
            embedder=self.embedding_engine,
            searcher=similarity_searcher,
        )

        return DefaultRAGPipeline(
            retriever=retriever,
            response_generator=self.response_generator,
        )
