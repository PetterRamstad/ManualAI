import logging
from collections.abc import Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.manuals import router as manuals_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.init_db import init_db

configure_logging()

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

    application.include_router(
        health_router,
        prefix="/api/v1",
    )

    application.include_router(
        manuals_router,
        prefix="/api/v1",
    )

    return application


app = create_app()