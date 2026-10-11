from app.extraction.pdfplumber_extractor import PdfPlumberExtractor
from app.processing.chunking import SimpleChunker, SimpleChunkerConfiguration
from app.processing.default_document_processor import ManualProcessingPipeline
from app.processing.document_processor import DocumentProcessor
from app.processing.embedding import (
    SentenceTransformerConfiguration,
    SentenceTransformerEmbeddingEngine,
)


class ProcessingPipelineFactory:
    """Creates and wires the document-processing pipeline."""

    def __init__(
        self,
        embedding_configuration: SentenceTransformerConfiguration | None = None,
    ) -> None:
        self._embedding_configuration = (
            embedding_configuration or SentenceTransformerConfiguration()
        )

    def create_document_processor(self) -> DocumentProcessor:
        chunker = SimpleChunker(
            configuration=SimpleChunkerConfiguration(),
        )
        embedding_engine = SentenceTransformerEmbeddingEngine(
            configuration=self._embedding_configuration,
        )
        return ManualProcessingPipeline(
            extractor=PdfPlumberExtractor(),
            chunker=chunker,
            embedding_engine=embedding_engine,
        )
