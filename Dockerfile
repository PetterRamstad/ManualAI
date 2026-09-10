FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

COPY alembic ./alembic
COPY alembic.ini ./
COPY docker-entrypoint.sh ./

COPY backend ./backend
COPY frontend ./frontend

RUN mkdir -p /app/data/database /app/data/uploads \
    && chmod +x /app/docker-entrypoint.sh \
    && useradd --create-home --uid 10001 manualai \
    && chown -R manualai:manualai /app

USER manualai

EXPOSE 8000

CMD ["/app/docker-entrypoint.sh"]