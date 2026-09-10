from pathlib import Path

from alembic.config import Config
from sqlalchemy import create_engine, engine, inspect

from alembic import command


def test_migrations_upgrade_empty_database_to_head(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "migration-test.db"
    database_url = f"sqlite:///{database_path}"

    alembic_config = Config("alembic.ini")

    alembic_config.attributes["database_url"] = database_url

    command.upgrade(
        alembic_config,
        "head",
    )

    engine = create_engine(database_url)

    try:
        inspector = inspect(engine)

        table_names = set(inspector.get_table_names())

        assert "alembic_version" in table_names
        assert "manuals" in table_names
        assert "processing_jobs" in table_names

    finally:
        engine.dispose()


def verify_tables_exist(engine: engine.Engine) -> None:
    inspector = inspect(engine)

    assert set(inspector.get_table_names()) >= {
        "manuals",
        "processing_jobs",
        "extracted_documents",
        "extracted_pages",
    }


def verify_extracted_documents_columns(engine: engine.Engine) -> None:
    inspector = inspect(engine)

    columns = {
        column["name"]
        for column in inspector.get_columns(
            "extracted_documents",
        )
    }

    assert columns == {
        "id",
        "manual_id",
        "created_at",
    }


def verify_extracted_pages_columns(engine: engine.Engine) -> None:
    inspector = inspect(engine)

    columns = {
        column["name"]
        for column in inspector.get_columns(
            "extracted_pages",
        )
    }

    assert columns == {
        "id",
        "extracted_document_id",
        "page_number",
        "text",
    }


def verify_foreign_keys(engine: engine.Engine) -> None:
    inspector = inspect(engine)

    foreign_keys = inspector.get_foreign_keys(
        "extracted_documents",
    )

    assert foreign_keys[0]["referred_table"] == "manuals"

    foreign_keys = inspector.get_foreign_keys(
        "extracted_pages",
    )

    assert foreign_keys[0]["referred_table"] == "extracted_documents"


def verify_unique_constraints(engine: engine.Engine) -> None:
    inspector = inspect(engine)

    unique_constraints = inspector.get_unique_constraints(
        "extracted_pages",
    )

    assert unique_constraints[0]["column_names"] == [
        "extracted_document_id",
        "page_number",
    ]
