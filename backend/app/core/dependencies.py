from fastapi import Request

from app.processing.runtime import ProcessingRuntime


def get_processing_runtime(
    request: Request,
) -> ProcessingRuntime:
    return request.app.state.processing_runtime
