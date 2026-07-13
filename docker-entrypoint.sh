#!/bin/sh

set -e

echo "Running database migrations..."

uv run --no-sync alembic upgrade head

echo "Starting ManualAI..."

exec uv run --no-sync uvicorn \
    app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --app-dir backend