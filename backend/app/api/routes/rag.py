from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_rag_runtime
from app.core.security import require_api_key
from app.db.session import get_db
from app.rag.models import RAGRequest
from app.rag.runtime import RAGRuntime
from app.schemas.rag_request import RAGRequestBody
from app.schemas.rag_response import CitationResponse, RAGResponseBody

router = APIRouter(
    prefix="/rag",
    tags=["rag"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]
RAGRuntimeDependency = Annotated[RAGRuntime, Depends(get_rag_runtime)]


@router.post(
    "/query",
    response_model=RAGResponseBody,
)
def query(
    _auth: Annotated[None, Depends(require_api_key)],
    request: RAGRequestBody,
    db: DatabaseSession,
    runtime: RAGRuntimeDependency,
) -> RAGResponseBody:
    pipeline = runtime.create_pipeline(db)

    response = pipeline.run(
        RAGRequest(
            query=request.query,
            top_k=request.top_k,
            candidate_k=request.candidate_k,
            score_threshold=request.score_threshold,
        ),
    )

    return RAGResponseBody(
        answer=response.generated_response.answer,
        citations=[
            CitationResponse(
                chunk_id=result.chunk.chunk_id,
                retrieval_score=result.retrieval_score,
                rank=result.rank,
                source=result.source,
                page_numbers=result.chunk.page_numbers,
            )
            for result in response.generated_response.citations
        ],
    )
