import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.health import router as health_router
from app.api.routes.manuals import router as manuals_router
from app.background.task_runner import (
    InProcessBackgroundTaskRunner,
)
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.extraction.pdfplumber_extractor import PdfPlumberExtractor
from app.processing.chunking.configuration import SimpleChunkerConfiguration
from app.processing.chunking.simple_chunker import SimpleChunker
from app.processing.default_document_processor import (
    DefaultDocumentProcessor,
)
from app.processing.orchestrator import ProcessingOrchestrator
from app.processing.recovery import ProcessingRecoveryService
from app.processing.runtime import ProcessingRuntime

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIRECTORY = PROJECT_ROOT / "frontend"

settings = get_settings()
logger = logging.getLogger(__name__)


def create_processing_runtime() -> ProcessingRuntime:
    task_runner = InProcessBackgroundTaskRunner(
        max_workers=settings.background_worker_count,
    )

    chunker = SimpleChunker(
        configuration=SimpleChunkerConfiguration(),
    )

    document_processor = DefaultDocumentProcessor(
        extractor=PdfPlumberExtractor(),
        chunker=chunker,
    )

    processing_orchestrator = ProcessingOrchestrator(
        session_factory=SessionLocal,
        document_processor=document_processor,
    )

    return ProcessingRuntime(
        task_runner=task_runner,
        orchestrator=processing_orchestrator,
    )


def create_app(
    initialize_database: Callable[[], None] = init_db,
    processing_runtime: ProcessingRuntime | None = None,
    processing_recovery_service: ProcessingRecoveryService | None = None,
    configure_application_logging: Callable[[], None] = configure_logging,
) -> FastAPI:
    if processing_runtime is None:
        processing_runtime = create_processing_runtime()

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

        logger.info(
            "Shutting down %s",
            settings.app_name,
        )

        processing_runtime.shutdown()

        logger.info("Background processing runtime shut down")

    application = FastAPI(
        title=settings.app_name,
        description=settings.app_description,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )

    application.state.processing_runtime = processing_runtime

    application.mount(
        "/static",
        StaticFiles(directory=FRONTEND_DIRECTORY),
        name="static",
    )

    application.include_router(
        health_router,
        prefix="/api/v1",
    )

    application.include_router(
        manuals_router,
        prefix="/api/v1",
    )

    @application.get(
        "/",
        include_in_schema=False,
    )
    def serve_frontend() -> FileResponse:
        return FileResponse(FRONTEND_DIRECTORY / "index.html")

    return application


app = create_app()
