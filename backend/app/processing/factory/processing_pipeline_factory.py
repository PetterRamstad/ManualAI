from app.extraction.pdfplumber_extractor import PdfPlumberExtractor
from app.processing.chunking import (
    SimpleChunker,
    SimpleChunkerConfiguration,
)
from app.processing.default_document_processor import (
    ManualProcessingPipeline,
)
from app.processing.document_processor import (
    DocumentProcessor,
)
from app.processing.embedding import (
    SentenceTransformerConfiguration,
    SentenceTransformerEmbeddingEngine,
)


class ProcessingPipelineFactory:
    """Creates the processing pipeline used by the application.

    This class acts as the composition root for document processing.
    It is responsible for selecting concrete implementations and wiring
    them together.
    """

    def create_document_processor(
        self,
    ) -> DocumentProcessor:
        chunker = SimpleChunker(
            configuration=SimpleChunkerConfiguration(),
        )

        embedding_engine = SentenceTransformerEmbeddingEngine(
            configuration=SentenceTransformerConfiguration(),
        )

        return ManualProcessingPipeline(
            extractor=PdfPlumberExtractor(),
            chunker=chunker,
            embedding_engine=embedding_engine,
        )
