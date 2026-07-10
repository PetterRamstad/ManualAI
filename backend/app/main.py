import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.health import router as health_router
from app.api.routes.manuals import router as manuals_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.init_db import init_db

configure_logging()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIRECTORY = PROJECT_ROOT / "frontend"

settings = get_settings()
logger = logging.getLogger(__name__)


def create_app(
    initialize_database: Callable[[], None] = init_db,
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info(
            "Starting %s in %s environment",
            settings.app_name,
            settings.environment,
        )

        initialize_database()
        logger.info("Database initialized")

        yield

        logger.info("Shutting down %s", settings.app_name)

    application = FastAPI(
        title=settings.app_name,
        description=settings.app_description,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )
    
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
        return FileResponse(
            FRONTEND_DIRECTORY / "index.html"
        )

    return application


app = create_app()