from fastapi import Request

from app.processing.runtime import ProcessingRuntime
from app.rag.runtime import RAGRuntime


def get_processing_runtime(request: Request) -> ProcessingRuntime:
    return request.app.state.processing_runtime


def get_rag_runtime(request: Request) -> RAGRuntime:
    return request.app.state.rag_runtime
