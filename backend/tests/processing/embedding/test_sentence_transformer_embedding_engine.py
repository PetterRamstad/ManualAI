from unittest.mock import MagicMock, patch

import pytest
from app.processing.chunking import DocumentChunk
from app.processing.embedding import (
    DocumentEmbedding,
    EmbeddingGenerationError,
    EmbeddingModelLoadError,
    SentenceTransformerConfiguration,
    SentenceTransformerEmbeddingEngine,
)


def create_chunk(
    chunk_id: int = 1,
    text: str = "Hello world",
) -> DocumentChunk:
    return DocumentChunk(
        chunk_id=chunk_id,
        text=text,
        page_numbers=(1,),
        start_offset=0,
        end_offset=len(text),
    )


def test_returns_configuration() -> None:
    configuration = SentenceTransformerConfiguration(
        model_name="custom-model",
    )

    engine = SentenceTransformerEmbeddingEngine(
        configuration=configuration,
    )

    assert engine.configuration == configuration


def test_embed_empty_returns_empty_tuple() -> None:
    engine = SentenceTransformerEmbeddingEngine()

    result = engine.embed(())

    assert result == ()


def test_model_is_loaded_lazily() -> None:
    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
    ) as mock_model:
        engine = SentenceTransformerEmbeddingEngine()

        mock_model.assert_not_called()

        _ = engine.model

        mock_model.assert_called_once()


def test_loads_model_with_configuration() -> None:
    configuration = SentenceTransformerConfiguration(
        model_name="custom-model",
        device="cpu",
    )

    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
    ) as mock_model:
        engine = SentenceTransformerEmbeddingEngine(
            configuration=configuration,
        )

        _ = engine.model

        mock_model.assert_called_once_with(
            "custom-model",
            device="cpu",
        )


def test_embed_returns_embeddings() -> None:
    fake_model = MagicMock()

    fake_model.encode.return_value = [
        [1.0, 2.0, 3.0],
        [4.0, 5.0, 6.0],
    ]

    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
        return_value=fake_model,
    ):
        engine = SentenceTransformerEmbeddingEngine()

        chunks = (
            create_chunk(
                chunk_id=1,
                text="First chunk",
            ),
            create_chunk(
                chunk_id=2,
                text="Second chunk",
            ),
        )

        result = engine.embed(chunks)

    expected = (
        DocumentEmbedding(
            chunk_id=1,
            model_name=engine.configuration.model_name,
            values=(1.0, 2.0, 3.0),
        ),
        DocumentEmbedding(
            chunk_id=2,
            model_name=engine.configuration.model_name,
            values=(4.0, 5.0, 6.0),
        ),
    )

    assert result == expected


def test_preserves_chunk_order() -> None:
    fake_model = MagicMock()

    fake_model.encode.return_value = [
        [0.1],
        [0.2],
        [0.3],
    ]

    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
        return_value=fake_model,
    ):
        engine = SentenceTransformerEmbeddingEngine()

        chunks = (
            create_chunk(
                chunk_id=10,
                text="A",
            ),
            create_chunk(
                chunk_id=20,
                text="B",
            ),
            create_chunk(
                chunk_id=30,
                text="C",
            ),
        )

        result = engine.embed(chunks)

    assert tuple(embedding.chunk_id for embedding in result) == (
        10,
        20,
        30,
    )


def test_calls_encode_with_configuration() -> None:
    fake_model = MagicMock()

    fake_model.encode.return_value = [
        [1.0],
    ]

    configuration = SentenceTransformerConfiguration(
        batch_size=16,
        normalize_embeddings=False,
    )

    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
        return_value=fake_model,
    ):
        engine = SentenceTransformerEmbeddingEngine(
            configuration=configuration,
        )

        engine.embed(
            (
                create_chunk(
                    text="Hello",
                ),
            )
        )

    fake_model.encode.assert_called_once_with(
        ("Hello",),
        batch_size=16,
        normalize_embeddings=False,
        convert_to_numpy=False,
    )


def test_translates_model_load_exception() -> None:
    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
        side_effect=RuntimeError("boom"),
    ):
        engine = SentenceTransformerEmbeddingEngine()

        with pytest.raises(
            EmbeddingModelLoadError,
        ):
            _ = engine.model


def test_translates_embedding_exception() -> None:
    fake_model = MagicMock()

    fake_model.encode.side_effect = RuntimeError(
        "Encoding failed",
    )

    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
        return_value=fake_model,
    ):
        engine = SentenceTransformerEmbeddingEngine()

        with pytest.raises(
            EmbeddingGenerationError,
        ):
            engine.embed((create_chunk(),))


def test_model_is_loaded_only_once() -> None:
    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
    ) as mock_model:
        engine = SentenceTransformerEmbeddingEngine()

        _ = engine.model
        _ = engine.model
        _ = engine.model

        mock_model.assert_called_once()


def test_embedding_contains_configuration_model_name() -> None:
    configuration = SentenceTransformerConfiguration(
        model_name="my-model",
    )

    fake_model = MagicMock()

    fake_model.encode.return_value = [
        [1.0],
    ]

    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
        return_value=fake_model,
    ):
        engine = SentenceTransformerEmbeddingEngine(
            configuration=configuration,
        )

        embedding = engine.embed((create_chunk(),))[0]

    assert embedding.model_name == "my-model"


def test_embedding_vectors_are_tuples() -> None:
    fake_model = MagicMock()
    fake_model.encode.return_value = [
        [1.0, 2.0, 3.0],
    ]
    with patch(
        "app.processing.embedding.sentence_transformer_embedding_engine.SentenceTransformer",
        return_value=fake_model,
    ):
        engine = SentenceTransformerEmbeddingEngine()

        embedding = engine.embed((create_chunk(),))[0]

    assert isinstance(
        embedding.values,
        tuple,
    )
    assert embedding.values == (
        1.0,
        2.0,
        3.0,
    )
