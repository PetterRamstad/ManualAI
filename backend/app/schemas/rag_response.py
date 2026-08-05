from pydantic import BaseModel


class CitationResponse(BaseModel):
    chunk_id: int
    similarity_score: float
    page_numbers: tuple[int, ...]


class RAGResponseBody(BaseModel):
    answer: str
    citations: list[CitationResponse]
