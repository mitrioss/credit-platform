# Data Service — Contributing Guide

## Требования

- Python 3.12+
- [Poetry](https://python-poetry.org/)
- Docker + Docker Compose (PostgreSQL, Redis, data-service)

Проверьте окружение:

```bash
python --version
poetry --version
docker compose version
```

## Быстрый старт (docker-compose)

В корне репозитория `docker-compose.yml` собирает образ `data-service` и поднимает всю инфраструктуру (PostgreSQL, Redis, миграции, data-service).

```bash
docker compose up -d
```

> Сервис внутри сети использует hostnames `postgres`, `data-service`, `redis`. При локальном запуске вне Docker используйте `localhost`.

## Локальный запуск

### Вариант 1 — Poetry

```bash
poetry install
cd services/antifraud-service
export PYTHONPATH="$PWD/src"
poetry run python src/app/service.py -c src/config/dev.yaml
```

### Вариант 2 — c активированным виртуальным окружением

```bash
poetry install
poetry env activate
source .venv/bin/activate   # пример
cd services/antifraud-service
export PYTHONPATH="$PWD/src"
python src/app/service.py -c src/config/dev.yaml
```

Swagger будет доступен на http://localhost:8003/docs.

## Docker-образ

```bash
docker compose build antifraud-service
docker compose up antifraud-service # инфраструктура должна быть поднята
```

## Тесты

```bash
cd services/antifraud-service
export PYTHONPATH="$PWD/src"

poetry run pytest -v
poetry run pytest src/tests/unit -v
poetry run pytest src/tests/integration -v
```

## Проверки кода

```bash
cd services/antifraud-service
poetry run mypy src
poetry run ruff check src
poetry run ruff check --fix src
```

## Перед отправкой MR

- `poetry run ruff check src`
- `poetry run mypy src`
- `poetry run pytest -v`
- `docker compose build data-service`
- Обновите `README.md` / `CHANGELOG.md`, если меняется внешний API или инфраструктура.
