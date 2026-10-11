from pydantic import BaseModel, Field, model_validator


class RAGRequestBody(BaseModel):
    query: str = Field(
        min_length=1,
        description="The user's question.",
    )
    top_k: int | None = Field(default=None, ge=1, le=50)
    candidate_k: int | None = Field(default=None, ge=1, le=200)
    score_threshold: float | None = Field(default=None, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validate_candidate_limit(self) -> "RAGRequestBody":
        if (
            self.top_k is not None
            and self.candidate_k is not None
            and self.candidate_k < self.top_k
        ):
            raise ValueError("candidate_k must be greater than or equal to top_k")
        return self
