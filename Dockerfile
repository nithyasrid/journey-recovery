FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

COPY pyproject.toml .
RUN pip install --no-cache-dir .

COPY app ./app
COPY tests ./tests
COPY scripts ./scripts
COPY docs ./docs
COPY alembic.ini .
COPY alembic ./alembic

EXPOSE 8000
