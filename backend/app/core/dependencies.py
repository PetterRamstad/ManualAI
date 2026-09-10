from functools import lru_cache

from fastapi import Request

from app.generation import ResponseGenerator
from app.generation.builders.default_prompt_builder import DefaultPromptBuilder
from app.generation.default_response_generator import (
    DefaultResponseGenerator,
)
from app.generation.providers.ollama import (
    OllamaConfiguration,
    OllamaLanguageModel,
)
from app.generation.providers.ollama.client import OllamaClient
from app.processing.runtime import ProcessingRuntime
from app.rag.default_rag_pipeline import DefaultRAGPipeline
from app.rag.pipeline import RAGPipeline
from app.rag.runtime import RAGRuntime
from app.retrieval import Retriever
from app.retrieval.cosine_similarity_searcher import (
    CosineSimilaritySearcher,
)
from app.retrieval.simple_retriever import SimpleRetriever
from app.services.embedding_retrieval_service import (
    EmbeddingRetrievalService,
)


def get_processing_runtime(
    request: Request,
) -> ProcessingRuntime:
    return request.app.state.processing_runtime


def get_rag_runtime(
    request: Request,
) -> RAGRuntime:
    return request.app.state.rag_runtime


@lru_cache
def get_response_generator() -> ResponseGenerator:
    prompt_builder = DefaultPromptBuilder()

    client = OllamaClient()

    language_model = OllamaLanguageModel(
        client=client,
        configuration=OllamaConfiguration(),
    )

    return DefaultResponseGenerator(
        prompt_builder=prompt_builder,
        language_model=language_model,
    )


@lru_cache
def get_retriever() -> Retriever:
    embedding_retrieval_service = EmbeddingRetrievalService()

    similarity_searcher = CosineSimilaritySearcher(
        embedding_retrieval_service=embedding_retrieval_service,
    )

    return SimpleRetriever(
        similarity_searcher=similarity_searcher,
    )


@lru_cache
def get_rag_pipeline() -> RAGPipeline:
    return DefaultRAGPipeline(
        retriever=get_retriever(),
        response_generator=get_response_generator(),
    )
