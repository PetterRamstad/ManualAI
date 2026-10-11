from pydantic import BaseModel, Field


class RAGRequestBody(BaseModel):
    query: str = Field(
        min_length=1,
        description="The user's question.",
    )
    top_k: int | None = Field(default=None, ge=1, le=50)
    candidate_k: int | None = Field(default=None, ge=1, le=200)
    score_threshold: float | None = Field(default=None, ge=0.0, le=1.0)
