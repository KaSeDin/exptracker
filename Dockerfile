FROM python:3.14

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV DB_PATH=/data/app.db \
    TEST_DB_PATH=/data/test.db

RUN apt-get update \
    && apt-get install -y --no-install-recommends sqlite3 uuid\
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

COPY . /app

RUN mkdir -p /data

EXPOSE 8000

CMD ["/bin/sh", "-c", "/app/init_db.sh && /app/populate_db.sh && exec uv run --no-sync uvicorn main:app --host 0.0.0.0 --port 8000"]