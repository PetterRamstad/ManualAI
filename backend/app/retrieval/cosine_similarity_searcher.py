from math import sqrt

from app.processing.chunking import DocumentChunk
from app.processing.embedding import (
    DocumentEmbedding,
    QueryEmbedding,
)
from app.services.embedding_retrieval_service import (
    EmbeddingRetrievalService,
)

from .similarity_search_result import SimilaritySearchResult
from .similarity_searcher import SimilaritySearcher


class CosineSimilaritySearcher(SimilaritySearcher):
    def __init__(
        self,
        retrieval_service: EmbeddingRetrievalService,
    ) -> None:
        self._retrieval_service = retrieval_service

    def search(
        self,
        query_embedding: QueryEmbedding,
        limit: int = 10,
    ) -> tuple[SimilaritySearchResult, ...]:

        embeddings = self._retrieval_service.list(
            model_name=query_embedding.model_name,
        )

        return self._rank(
            query_embedding=query_embedding,
            embeddings=embeddings,
            limit=limit,
        )

    def _rank(
        self,
        query_embedding: QueryEmbedding,
        embeddings: tuple[tuple[DocumentChunk, DocumentEmbedding], ...],
        limit: int,
    ) -> tuple[SimilaritySearchResult, ...]:

        retrival_results = []

        for chunk, embedding in embeddings:
            similarity = self._cosine_similarity(
                query_embedding.values,
                embedding.values,
            )

            retrival_results.append(
                SimilaritySearchResult(
                    chunk=chunk,
                    similarity_score=similarity,
                ),
            )

        retrival_results.sort(
            key=lambda result: result.similarity_score,
            reverse=True,
        )

        return tuple(retrival_results[:limit])

    @staticmethod
    def _cosine_similarity(
        left: tuple[float, ...],
        right: tuple[float, ...],
    ) -> float:

        numerator = sum(
            a * b
            for a, b in zip(
                left,
                right,
                strict=True,
            )
        )

        left_norm = sqrt(sum(value * value for value in left))

        right_norm = sqrt(sum(value * value for value in right))

        if left_norm == 0 or right_norm == 0:
            return 0.0

        return numerator / (left_norm * right_norm)
