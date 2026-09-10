from pathlib import Path

from sqlalchemy.orm import Session

from app.extraction.extractor import PDFExtractor
from app.models.manual import Manual
from app.processing.chunking.chunker import Chunker
from app.processing.document_processor import DocumentProcessor
from app.processing.embedding.embedding_engine import EmbeddingEngine
from app.services.chunk_persistence_service import (
    ChunkPersistenceService,
)
from app.services.embedding_persistence_service import (
    EmbeddingPersistenceService,
)
from app.services.extraction_persistence_service import (
    ExtractionPersistenceService,
)


class ManualProcessingPipeline(DocumentProcessor):
    """Default implementation of the document processing pipeline."""

    def __init__(
        self,
        extractor: PDFExtractor,
        chunker: Chunker,
        embedding_engine: EmbeddingEngine,
    ) -> None:
        self._extractor = extractor
        self._chunker = chunker
        self._embedding_engine = embedding_engine

    def process(
        self,
        db: Session,
        manual: Manual,
    ) -> None:
        extraction_result = self._extractor.extract(
            Path(manual.file_path),
        )

        extraction_persistence = ExtractionPersistenceService(db)

        extracted_document = extraction_persistence.replace(
            manual=manual,
            extraction=extraction_result,
        )

        chunks = self._chunker.chunk(
            extraction_result,
        )

        chunk_persistence = ChunkPersistenceService(db)

        stored_chunks = chunk_persistence.replace(
            extracted_document=extracted_document,
            chunks=chunks,
        )

        embeddings = self._embedding_engine.embed(
            chunks,
        )

        embedding_persistence = EmbeddingPersistenceService(db)

        embedding_persistence.replace(
            stored_chunks=stored_chunks,
            embeddings=embeddings,
        )
