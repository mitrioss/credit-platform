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

### Установка через Helm (рекомендуется)

В корне репозитория лежит chart `helm/data-service`. Для установки в namespace `test`:

```bash
helm upgrade --install data-service-dsapronov helm/data-service -n test
```

### Посмотреть установленные Helm-чарты
```bash
helm list -n test
```

### Удаление через Helm
```bash
helm uninstall data-service-dsapronov -n test
```

Что настроить перед установкой:
- убедиться, что в кластер загружен секрет для приватного реестра: `kubectl get secret gitlab-regcred -n test`;
- Перед запуском Deployment проверьте, что секрет есть в namespace test, либо примените его:
```bash
kubectl apply -f services/data-service/manifest/secret.yaml -n test
kubectl get secret db-credentials-dsapronov -n test
```
- база и Kafka уже доступны (readiness проверяет обе);
- при необходимости переопределить значения (тег образа, ресурсы и конфиг) можно через отдельный values-файл

### Ручные манифесты

Манифесты расположены в `services/data-service/manifest/`:
- `configmap.yaml` — переменные FastAPI и Kafka consumer.
- `secret.yaml` — строка подключения к PostgreSQL (`DATABASE_URL`).
- `deployment.yaml`, `service.yaml` — объекты `data-service-dsapronov`.

---

### Подготовка

1. Убедитесь, что `DATABASE_URL` указывает на доступный кластер PostgreSQL.
2. Убедитесь, что образ в `deployment.yaml` указывает на актуальный тег:
   ```
   shift.gitlab.yandexcloud.net:5050/shift-python/y2025/homeworks/sapronov-d/end2end-project/data-service:<tag>
   ```
3. При необходимости обновите Kafka topic/host и образ в `deployment.yaml`.

---

### Применение и проверка

#### Устанавливаем namespace для kubectl по умолчанию (делается один раз)

```bash
kubectl config set-context --current --namespace=test
```

#### Применение манифестов data-service

```bash
# ConfigMap — конфигурация сервиса
kubectl apply -f services/data-service/manifest/configmap.yaml

# Job migrate — выполняем миграции PostgreSQL
kubectl apply -f services/data-service/manifest/job-migrate.yaml

# Secret — пароли
kubectl apply -f services/data-service/manifest/secret.yaml

# Deployment — запускаем сам сервис
kubectl apply -f services/data-service/manifest/deployment.yaml

# Service — создаём доступ внутри кластера
kubectl apply -f services/data-service/manifest/service.yaml
```

#### Проверка миграций

```bash
# Список джобов (чтобы убедиться, что миграция создалась)
kubectl get jobs

# Логи джоба миграции
kubectl logs -l job-name=data-service-migrate-dsapronov --tail=100 -f

# Удаляем джоб, если он уже выполнился
kubectl delete job data-service-migrate-dsapronov --ignore-not-found
```

#### Перезапуск data-service

```bash
kubectl rollout restart deployment data-service-dsapronov
```

#### Отладка pod data-service

```bash
# Список подов data-service
kubectl get pods -l app=data-service

# Описание пода
kubectl describe pod data-service-dsapronov-xxxxxxxxxx-yyyyy

# Логи контейнера (если в поде несколько контейнеров, указываем -c)
kubectl logs data-service-dsapronov-xxxxxxxxxx-yyyyy
```

#### Port-forward

```bash
# Проброс порта на 8081 → порт сервиса 8001
kubectl port-forward svc/data-service-dsapronov 8082:8002
```

#### Удаление Deployment data-service

``` bash
kubectl delete deployment data-service-dsapronov --ignore-not-found
```

Readiness-хендлер проверяет PostgreSQL и Kafka, поэтому зависимости должны быть развёрнуты заранее.

## Перед отправкой MR

- `poetry run ruff check src`
- `poetry run mypy src`
- `poetry run pytest -v`
- `docker compose build data-service`
- Обновите `README.md` / `CHANGELOG.md`, если меняется внешний API или инфраструктура.
