from pydantic import BaseModel, Field


class RAGRequestBody(BaseModel):
    query: str = Field(
        min_length=1,
        description="The user's question.",
    )
