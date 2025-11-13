# Data Service — Contributing Guide

## Требования
- Python 3.12+
- [Poetry](https://python-poetry.org/)
- Docker + Docker Compose (PostgreSQL, Kafka, Redis)

Проверьте окружение:
```bash
python --version
poetry --version
docker compose version
```

## Быстрый старт (docker-compose)

В корне репозитория `docker-compose.yml` собирает образ `data-service` и поднимает всю инфраструктуру (PostgreSQL, Kafka, Redis, pgAdmin, Kafka UI, миграции).
```bash
docker compose up -d postgres kafka redis pgadmin kafka-ui migrations data-service
```

> Сервис внутри сети использует hostnames `postgres`, `kafka`, `redis`. При локальном запуске вне Docker используйте `localhost`.

## Локальный запуск

### Вариант 1 — Poetry
```bash
poetry install
cd services/data-service
export PYTHONPATH="$PWD/src"
export DATABASE_URL="postgresql+asyncpg://shift_user:shift_password@localhost:5432/data_service"
poetry run python src/app/service.py -c src/app/config/dev.yaml
```

### Вариант 2 — c активированным виртуальным окружением
```bash
poetry install
poetry env activate
source .venv/bin/activate   # пример
cd services/data-service
export PYTHONPATH="$PWD/src"
export DATABASE_URL="postgresql+asyncpg://shift_user:shift_password@localhost:5432/data_service"
python src/app/service.py -c src/app/config/dev.yaml
```

Swagger будет доступен на http://localhost:8002/docs.

## Alembic миграции

```bash
cd services/data-service
export DATABASE_URL="postgresql+asyncpg://shift_user:shift_password@localhost:5432/data_service"

poetry run alembic upgrade head       # применить миграции
poetry run alembic revision -m "..."  # создать новую (при необходимости)
```

## Docker-образ
```bash
docker compose build data-service
docker compose up data-service                  # инфраструктура должна быть поднята
docker compose run --rm data-service \
  python services/data-service/src/app/service.py -c services/data-service/src/app/config/dev.yaml
```

## Тесты
```bash
cd services/data-service
export PYTHONPATH="$PWD/src"
export DATABASE_URL_TESTS="postgresql+asyncpg://test_user:test_password@localhost:5433/test_data_service"

poetry run pytest -v
poetry run pytest src/tests/unit -v
poetry run pytest src/tests/integration -v
```

## Проверки кода
```bash
cd services/data-service
poetry run mypy src
poetry run ruff check src
poetry run ruff check --fix src
```

## Kubernetes

Манифесты расположены в `services/data-service/manifest/`:
- `configmap.yaml` — переменные FastAPI и Kafka consumer.
- `secret.yaml` — строка подключения к PostgreSQL (`DATABASE_URL`).
- `deployment.yaml`, `service.yaml` — `data-service-dsapronov`.

### Подготовка
1. Убедитесь, что `DATABASE_URL` указывает на доступный кластер PostgreSQL.
2. При необходимости обновите Kafka topic/host и образ в `deployment.yaml`.

### Применение и проверка
```bash
export NAMESPACE=test
kubectl apply -n $NAMESPACE -f services/data-service/manifest/configmap.yaml
kubectl apply -n $NAMESPACE -f services/data-service/manifest/job-migrate.yaml
kubectl apply -n $NAMESPACE -f services/data-service/manifest/secret.yaml
kubectl apply -n $NAMESPACE -f services/data-service/manifest/deployment.yaml
kubectl apply -n $NAMESPACE -f services/data-service/manifest/service.yaml

kubectl get jobs -n $NAMESPACE
kubectl logs -n $NAMESPACE -l job-name=data-service-migrate-dsapronov --tail=100 -f
kubectl delete job data-service-migrate-dsapronov -n $NAMESPACE --ignore-not-found

kubectl delete deployment data-service-dsapronov -n $NAMESPACE
kubectl describe pod -n $NAMESPACE data-service-dsapronov-
kubectl logs -n $NAMESPACE data-service-dsapronov- -c data-service
kubectl get pods -n $NAMESPACE -l app=data-service
kubectl port-forward -n $NAMESPACE svc/data-service-dsapronov 8082:8002
curl -f http://localhost:8082/health/ready
```

Readiness-хендлер проверяет PostgreSQL и Kafka, поэтому зависимости должны быть развёрнуты заранее.

## Перед отправкой MR
- `poetry run ruff check src`
- `poetry run mypy src`
- `poetry run pytest -v`
- `docker compose build data-service`
- Обновите `README.md` / `CHANGELOG.md`, если меняется внешний API или инфраструктура.
