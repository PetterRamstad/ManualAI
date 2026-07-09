import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["health"],
)


@router.get("/health")
def health_check(
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    logger.info("Health check requested")

    db.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected",
    }
