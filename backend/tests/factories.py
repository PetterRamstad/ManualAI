from app.generation import GeneratedResponse, Prompt
from app.processing.chunking import DocumentChunk
from app.rag.models import RAGRequest, RAGResponse
from app.retrieval import RetrievalResult, SimilaritySearchResult


def create_generated_response(
    *,
    answer: str = "Generated answer.",
    citations: tuple[RetrievalResult, ...] = (),
) -> GeneratedResponse:
    converted = tuple(
        result
        if isinstance(result, RetrievalResult)
        else result.to_retrieval_result(rank=index)
        for index, result in enumerate(citations, start=1)
    )
    return GeneratedResponse(
        answer=answer,
        citations=converted,
    )


def create_rag_request(
    *,
    query: str = "What is ManualAI?",
) -> RAGRequest:
    return RAGRequest(
        query=query,
    )


def create_rag_response(
    *,
    generated_response: GeneratedResponse | None = None,
) -> RAGResponse:
    return RAGResponse(
        generated_response=(
            generated_response
            if generated_response is not None
            else create_generated_response()
        ),
    )


def create_document_chunk(
    text: str = "Sample chunk.",
    *,
    chunk_id: int = 0,
    page_numbers: tuple[int, ...] = (1,),
    start_offset: int = 0,
    end_offset: int | None = None,
) -> DocumentChunk:
    if end_offset is None:
        end_offset = start_offset + len(text)

    return DocumentChunk(
        chunk_id=chunk_id,
        text=text,
        page_numbers=page_numbers,
        start_offset=start_offset,
        end_offset=end_offset,
    )


def create_similarity_search_result(
    text: str = "Sample chunk.",
    *,
    score: float = 0.85,
    chunk: DocumentChunk | None = None,
) -> SimilaritySearchResult:
    return SimilaritySearchResult(
        chunk=chunk or create_document_chunk(text),
        similarity_score=score,
    )


def create_prompt(
    *,
    system: str | None = None,
    user: str = "Fake prompt",
) -> Prompt:
    return Prompt(
        system=system,
        user=user,
    )
