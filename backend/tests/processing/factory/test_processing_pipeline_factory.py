from app.processing.default_document_processor import (
    ManualProcessingPipeline,
)
from app.processing.factory.processing_pipeline_factory import ProcessingPipelineFactory
from tests.processing.processor.test_default_document_processor import processor

def test_processing_pipeline_factory_creates_document_processor() -> None:
    factory = ProcessingPipelineFactory()

    processor = factory.create_document_processor()

    assert isinstance(
        processor,
        ManualProcessingPipeline,
    )