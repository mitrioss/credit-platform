# Scoring Service — Contributing Guide

## Требования

- Python 3.12+
- [Poetry](https://python-poetry.org/)
- Docker + Docker Compose (Kafka, PostgreSQL, Redis, Data Service)

Проверьте окружение:

```bash
python --version
poetry --version
docker compose version
```

## Быстрый старт (docker-compose)

`docker-compose.yml` собирает образ `scoring-service` и поднимает зависимости:
```bash
docker compose up -d kafka kafka-ui redis postgres data-service scoring-service
```

- Kafka внутри сети доступна по `kafka:29092` (с хоста — `localhost:9092`);
- Data Service — `http://data-service:8002`;
- Сервис слушает `0.0.0.0:8001`.

> Для запуска вне Docker обновите `src/app/config/dev.yaml`, указав `data_service_url: http://localhost:8002` и `kafka.host: localhost`.

## Локальный запуск из исходников

### Вариант 1 — через Poetry

```bash
poetry install
cd services/scoring-service
export PYTHONPATH="$PWD/src"
poetry run python src/app/service.py -c src/app/config/dev.yaml
```

### Вариант 2 — активировать виртуальное окружение

```bash
poetry install
poetry env activate
source .venv/bin/activate    # пример
cd services/scoring-service
export PYTHONPATH="$PWD/src"
python src/app/service.py -c src/app/config/dev.yaml
```

Swagger доступен на http://localhost:8001/docs.

## Docker-образ

```bash
docker compose build scoring-service
docker compose up scoring-service
docker compose run --rm scoring-service \
  python services/scoring-service/src/app/service.py -c services/scoring-service/src/app/config/dev.yaml
```

## Тесты

```bash
cd services/scoring-service
export PYTHONPATH="$PWD/src"

poetry run pytest -v
poetry run pytest src/tests/unit -v
poetry run pytest src/tests/integration -v
```

## Проверки кода

```bash
cd services/scoring-service
poetry run mypy src
poetry run ruff check src
poetry run ruff check --fix src
```

## Kubernetes

### Установка через Helm (рекомендуется)

В корне репозитория лежит chart `helm/scoring-service`. Для установки в namespace `test`:

```bash
helm upgrade --install scoring-service-dsapronov helm/scoring-service -n test
```

### Посмотреть установленные Helm-чарты
```bash
helm list -n test
```

### Удаление через Helm
```bash
helm uninstall scoring-service-dsapronov -n test
```

Что настроить перед установкой:
- убедиться, что в кластер загружен секрет для приватного реестра: `kubectl get secret gitlab-regcred -n test`;
- data-service и Kafka уже доступны (readiness проверяет обе);
- при необходимости переопределить значения (тег образа, ресурсы и конфиг) можно через отдельный values-файл

### Ручные манифесты

Манифесты расположены в `services/scoring-service/manifest/`:
- `configmap.yaml` — переменные FastAPI и клиента Data Service, Kafka 
- `deployment.yaml`, `service.yaml` — объекты `scoring-service-dsapronov`.

---

### Подготовка

1. Проверьте `API_DATA_SERVICE_URL`, таймауты, Kafka topic в ConfigMap.
2. Обновите образ в deployment при необходимости:
   ```
   shift.gitlab.yandexcloud.net:5050/shift-python/y2025/homeworks/sapronov-d/end2end-project/scoring-service:<tag>
   ```

---

### Применение и проверка

#### Устанавливаем namespace для kubectl по умолчанию (делается один раз)

```bash
kubectl config set-context --current --namespace=test
```

#### Применение манифестов scoring-service

```bash
# ConfigMap — конфигурация сервиса
kubectl apply -f services/scoring-service/manifest/configmap.yaml

# Deployment — запускаем сам сервис
kubectl apply -f services/scoring-service/manifest/deployment.yaml

# Service — создаём доступ внутри кластера
kubectl apply -f services/scoring-service/manifest/service.yaml
```

#### Перезапуск scoring-service

```bash
kubectl rollout restart deployment scoring-service-dsapronov
```

#### Отладка pod scoring-service

```bash
# Список подов scoring-service
kubectl get pods -l app=scoring-service

# Описание пода
kubectl describe pod scoring-service-dsapronov-xxxxxxxxxx-yyyyy

# Логи контейнера (если в поде несколько контейнеров, указываем -c)
kubectl logs scoring-service-dsapronov-xxxxxxxxxx-yyyyy
```

#### Port-forward

```bash
# Проброс порта на 8081 → порт сервиса 8001
kubectl port-forward svc/scoring-service-dsapronov 8081:8001
```

Readiness-проба проверяет соединение с Kafka и `data-service /health/live`, поэтому зависимости должны быть развёрнуты заранее.

#### Удаление Deployment scoring-service

``` bash
kubectl delete deployment scoring-service-dsapronov --ignore-not-found
```

## Перед отправкой MR

- `poetry run ruff check src`
- `poetry run mypy src`
- `poetry run pytest -v`
- `docker compose build scoring-service`
- При изменении API/инфраструктуры обновите `README.md` и `CHANGELOG.md`.
