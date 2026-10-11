import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.health import router as health_router
from app.api.routes.manuals import router as manuals_router
from app.api.routes.rag import router as rag_router
from app.background.task_runner import InProcessBackgroundTaskRunner
from app.core.config import get_settings
from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.generation.builders.default_prompt_builder import DefaultPromptBuilder
from app.generation.default_response_generator import DefaultResponseGenerator
from app.generation.providers.ollama import OllamaConfiguration, OllamaLanguageModel
from app.processing.embedding import (
    SentenceTransformerConfiguration,
    SentenceTransformerEmbeddingEngine,
)
from app.processing.factory import ProcessingPipelineFactory
from app.processing.orchestrator import ProcessingOrchestrator
from app.processing.recovery import ProcessingRecoveryService
from app.processing.runtime import ProcessingRuntime
from app.rag.runtime import RAGRuntime

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIRECTORY = PROJECT_ROOT / "frontend"

settings = get_settings()
logger = logging.getLogger(__name__)


def create_processing_runtime() -> ProcessingRuntime:
    task_runner = InProcessBackgroundTaskRunner(
        max_workers=settings.background_worker_count,
    )

    factory = ProcessingPipelineFactory(
        embedding_configuration=SentenceTransformerConfiguration(
            model_name=settings.embedding_model_name,
            device=settings.embedding_device,
            batch_size=settings.embedding_batch_size,
        ),
    )

    processing_orchestrator = ProcessingOrchestrator(
        session_factory=SessionLocal,
        document_processor=factory.create_document_processor(),
    )

    return ProcessingRuntime(
        task_runner=task_runner,
        orchestrator=processing_orchestrator,
    )


def create_rag_runtime() -> RAGRuntime:
    embedding_engine = SentenceTransformerEmbeddingEngine(
        configuration=SentenceTransformerConfiguration(
            model_name=settings.embedding_model_name,
            device=settings.embedding_device,
            batch_size=settings.embedding_batch_size,
        ),
    )

    response_generator = DefaultResponseGenerator(
        prompt_builder=DefaultPromptBuilder(),
        language_model=OllamaLanguageModel(
            configuration=OllamaConfiguration(
                host=settings.ollama_host,
                model_name=settings.ollama_model_name,
                timeout=settings.ollama_timeout,
            ),
        ),
    )

    return RAGRuntime(
        embedding_engine=embedding_engine,
        response_generator=response_generator,
    )


def create_app(
    initialize_database: Callable[[], None] = init_db,
    processing_runtime: ProcessingRuntime | None = None,
    processing_recovery_service: ProcessingRecoveryService | None = None,
    rag_runtime: RAGRuntime | None = None,
) -> FastAPI:
    if settings.retrieval_backend.lower() != "sqlite":
        raise ValueError(
            "Unsupported RETRIEVAL_BACKEND. Only 'sqlite' is implemented; "
            "Qdrant integration is not available yet."
        )

    if processing_runtime is None:
        processing_runtime = create_processing_runtime()

    if rag_runtime is None:
        rag_runtime = create_rag_runtime()

    if processing_recovery_service is None:
        processing_recovery_service = ProcessingRecoveryService(
            session_factory=SessionLocal,
            processing_runtime=processing_runtime,
        )

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        logger.info(
            "Starting %s in %s environment",
            settings.app_name,
            settings.environment,
        )
        initialize_database()
        logger.info("Database initialized")
        processing_recovery_service.recover()
        logger.info("Processing recovery completed")
        yield
        logger.info("Shutting down %s", settings.app_name)
        processing_runtime.shutdown()
        logger.info("Background processing runtime shut down")

    application = FastAPI(
        title=settings.app_name,
        description=settings.app_description,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=[
            origin.strip()
            for origin in settings.cors_origins.split(",")
            if origin.strip()
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.state.processing_runtime = processing_runtime
    application.state.rag_runtime = rag_runtime
    application.mount(
        "/static",
        StaticFiles(directory=FRONTEND_DIRECTORY),
        name="static",
    )
    application.include_router(health_router, prefix="/api/v1")
    application.include_router(manuals_router, prefix="/api/v1")
    application.include_router(rag_router, prefix="/api/v1")

    @application.get("/", include_in_schema=False)
    def serve_frontend() -> FileResponse:
        return FileResponse(FRONTEND_DIRECTORY / "index.html")

    return application


app = create_app()
