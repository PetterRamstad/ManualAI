from app.processing.embedding import QueryEmbeddingEngine

from .configuration import RetrieverConfiguration
from .protocol import Retriever
from .request import RetrievalRequest
from .result import RetrievalResult
from .reranker import Reranker
from .similarity_search_result import SimilaritySearchResult
from .similarity_searcher import SimilaritySearcher


class SimpleRetriever(Retriever):
    """Default retrieval orchestration implementation.

    The new API accepts `RetrievalRequest`. A small compatibility path is
    retained for the legacy `retrieve(query, limit=...)` form while existing
    callers migrate.
    """

    def __init__(
        self,
        embedder: QueryEmbeddingEngine | None = None,
        searcher: SimilaritySearcher | None = None,
        reranker: Reranker | None = None,
        configuration: RetrieverConfiguration | None = None,
        *,
        similarity_searcher: SimilaritySearcher | None = None,
    ) -> None:
        self._embedder = embedder
        self._searcher = searcher or similarity_searcher
        self._reranker = reranker
        self._configuration = configuration or RetrieverConfiguration()

        if self._embedder is None or self._searcher is None:
            raise TypeError("SimpleRetriever requires embedder and searcher.")

    @property
    def configuration(self) -> RetrieverConfiguration:
        return self._configuration

    def retrieve(
        self,
        request: RetrievalRequest | str,
        limit: int | None = None,
    ) -> tuple[RetrievalResult | SimilaritySearchResult, ...]:
        if isinstance(request, str):
            retrieval_request = RetrievalRequest(
                query=request,
                top_k=limit or self.configuration.default_limit,
                candidate_k=limit or self.configuration.default_limit,
            )
            legacy = True
        else:
            retrieval_request = request
            legacy = False

        query_embedding = self._embedder.embed(retrieval_request.query)

        dense_results = self._searcher.search(
            query_embedding=query_embedding,
            limit=max(
                retrieval_request.candidate_k,
                retrieval_request.top_k,
            ),
        )

        candidates = tuple(
            result.to_retrieval_result(rank=index)
            for index, result in enumerate(dense_results, start=1)
            if result.similarity_score >= retrieval_request.score_threshold
        )

        if self._reranker is not None:
            candidates = self._reranker.rerank(
                retrieval_request.query,
                candidates,
            )

        results = tuple(
            RetrievalResult(
                chunk=result.chunk,
                retrieval_score=result.retrieval_score,
                rank=index,
                source=result.source,
            )
            for index, result in enumerate(candidates[: retrieval_request.top_k], start=1)
        )

        if legacy:
            return tuple(
                SimilaritySearchResult(
                    chunk=result.chunk,
                    similarity_score=result.retrieval_score,
                )
                for result in results
            )

        return results
