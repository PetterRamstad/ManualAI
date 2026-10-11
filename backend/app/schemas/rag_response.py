from pydantic import BaseModel, ConfigDict


class CitationResponse(BaseModel):
    chunk_id: int
    retrieval_score: float
    rank: int
    source: str
    page_numbers: tuple[int, ...]


class RAGResponseBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answer: str
    citations: list[CitationResponse]
