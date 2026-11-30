FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app
ENV PYTHONPATH=/app/app

RUN pip install --no-cache-dir "poetry==2.4.1" \
    && poetry config virtualenvs.create false

COPY pyproject.toml poetry.lock ./
RUN poetry install --no-root --without dev

# Small local Redis for the demo: Render Key Value asks for a card, so the
# service runs its own Redis on 127.0.0.1. Data is ephemeral, which is fine
# for rate limits and refresh-token blacklisting on a single instance.
RUN apt-get update \
    && apt-get install -y --no-install-recommends redis-server \
    && rm -rf /var/lib/apt/lists/*

COPY alembic.ini ./
COPY alembic ./alembic
COPY app ./app

CMD ["sh", "-c", "redis-server --save '' --appendonly no --daemonize yes && alembic upgrade head && uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
