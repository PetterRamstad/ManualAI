from app.db.session import SessionLocal
from sqlalchemy import text


def test_database_connection() -> None:
    db = SessionLocal()

    try:
        result = db.execute(text("SELECT 1"))

        assert result.scalar() == 1
    finally:
        db.close()
