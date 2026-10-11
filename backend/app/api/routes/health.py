import logging
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/health",
    tags=["health"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]


@router.get("")
def health_check(db: DatabaseSession) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {
        "status": "healthy",
        "database": "connected",
    }


@router.get("/ready")
def readiness_check(
    db: DatabaseSession,
    response: Response,
) -> dict[str, object]:
    settings = get_settings()
    components: dict[str, str] = {}

    try:
        db.execute(text("SELECT 1"))
        components["database"] = "ready"
    except Exception:
        logger.exception("Database readiness check failed")
        components["database"] = "unavailable"

    try:
        with httpx.Client(timeout=2.0) as client:
            model_response = client.get(
                f"{settings.ollama_host.rstrip('/')}/api/tags",
            )
            model_response.raise_for_status()
            payload = model_response.json()

        available_models = {
            str(model.get("name", ""))
            for model in payload.get("models", [])
            if isinstance(model, dict)
        }
        configured_model = settings.ollama_model_name
        if configured_model in available_models:
            components["ollama"] = "ready"
            components["ollama_model"] = "ready"
        else:
            components["ollama"] = "ready"
            components["ollama_model"] = "missing"
    except Exception:
        logger.exception("Ollama readiness check failed")
        components["ollama"] = "unavailable"
        components["ollama_model"] = "unavailable"

    ready = all(value == "ready" for value in components.values())
    response.status_code = (
        status.HTTP_200_OK if ready else status.HTTP_503_SERVICE_UNAVAILABLE
    )

    return {
        "status": "ready" if ready else "degraded",
        "ready": ready,
        "components": components,
    }
