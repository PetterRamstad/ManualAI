FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

COPY backend ./backend
COPY frontend ./frontend

RUN mkdir -p /app/data/database /app/data/uploads \
    && useradd --create-home --uid 10001 manualai \
    && chown -R manualai:manualai /app

USER manualai

EXPOSE 8000

CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--app-dir", "backend"]