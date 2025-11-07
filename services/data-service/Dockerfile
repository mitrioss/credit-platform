FROM python:3.12-alpine AS builder

ENV PIP_NO_CACHE_DIR=1 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1

RUN apk add --no-cache \
    gcc \
    musl-dev \
    python3-dev \
    libffi-dev \
    openssl-dev \
    cargo \
    zlib-dev

RUN pip install poetry==1.8.3

WORKDIR /app

COPY pyproject.toml poetry.lock ./
COPY services/common ./services/common

RUN poetry install --no-ansi --without dev

FROM python:3.12-alpine

ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH="/app/services/data-service/src"

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY services/common ./services/common
COPY services/data-service/src ./services/data-service/src
COPY services/data-service/alembic.ini ./services/data-service/alembic.ini

ENTRYPOINT ["python", "services/data-service/src/app/service.py"]
CMD ["-c", "services/data-service/src/app/config/dev.yaml"]
