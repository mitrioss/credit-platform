# Flow Selection Service — Contributing Guide

## Требования

- Python 3.12+
- [Poetry](https://python-poetry.org/)
- Docker + Docker Compose (для Redis, Kafka, Data Service)

Проверьте окружение:

```bash
python --version
poetry --version
docker compose version
```

## Быстрый старт (docker-compose)

`docker-compose.yml` в корне репозитория собирает образ сервиса и поднимает зависимости.
```bash
docker compose up -d redis kafka data-service flow-selection-service
```

- Внутри сети сервис слушает `0.0.0.0:8000`.
- HTTP-клиент обращается к Data Service по `http://data-service:8002`.
- Redis доступен по `redis:6379`.

> Если запускаете сервис вне Docker, обновите `src/app/config/dev.yaml`, указав `data_service_url: http://localhost:8002` и `redis.host: localhost`.

## Локальный запуск из исходников

### Вариант 1 — Poetry

```bash
poetry install
cd services/flow-selection-service
export PYTHONPATH="$PWD/src"
poetry run python src/app/service.py -c src/app/config/dev.yaml
```

### Вариант 2 — активированное виртуальное окружение

```bash
poetry install
poetry env activate  # команда для активации появится в выводе
source .venv/bin/activate  # пример
cd services/flow-selection-service
export PYTHONPATH="$PWD/src"
python src/app/service.py -c src/app/config/dev.yaml
```

После старта проверьте, что Swagger доступен на http://localhost:8000/docs.

## Docker-образ

```bash
docker compose build flow-selection-service
docker compose up flow-selection-service           # инфраструктура должна быть запущена
docker compose run --rm flow-selection-service \
  python services/flow-selection-service/src/app/service.py -c services/flow-selection-service/src/app/config/dev.yaml
```

## Тесты

```bash
cd services/flow-selection-service
export PYTHONPATH="$PWD/src"

poetry run pytest -v
poetry run pytest src/tests/unit -v
poetry run pytest src/tests/integration -v
```

## Проверки кода

```bash
cd services/flow-selection-service
poetry run mypy src
poetry run ruff check src
poetry run ruff check --fix src
```

## Kubernetes

### Установка через Helm (рекомендуется)

В корне репозитория лежит chart `helm/flow-selection-service`. Для установки в namespace `test`:

```bash
helm upgrade --install flow-selection-service-dsapronov helm/flow-selection-service -n test
```

### Посмотреть установленные Helm-чарты
```bash
helm list -n test
```

### Удаление через Helm
```bash
helm uninstall flow-selection-service-dsapronov -n test
```

Что настроить перед установкой:
- убедиться, что в кластер загружен секрет для приватного реестра: `kubectl get secret gitlab-regcred -n test`;
- Перед запуском Deployment проверьте, что секрет есть в namespace test, либо примените его:
```bash
kubectl apply -f services/flow-selection-service/manifest/secret.yaml
kubectl get secret redis-credentials-dsapronov -n test
```
- data-service уже доступен (readiness проверяет);
- при необходимости переопределить значения (тег образа, ресурсы и конфиг) можно через отдельный values-файл

### Ручные манифесты

Манифесты лежат в `services/flow-selection-service/manifest/`:
- `configmap.yaml` — параметры FastAPI, клиента Data Service и Redis (`host/port/ttl/prefix`).
- `secret.yaml` — пароль Redis (`REDIS_PASSWORD`).
- `deployment.yaml`, `service.yaml` — объекты `flow-selection-service-dsapronov`.

---

### Подготовка

1. Убедитесь, что `API_DATA_SERVICE_URL`, `REDIS_PASSWORD` указаны верно.
2. Убедитесь, что образ в `deployment.yaml` указывает на актуальный тег:
   ```
   shift.gitlab.yandexcloud.net:5050/shift-python/y2025/homeworks/sapronov-d/end2end-project/flow-selection-service:<tag>
   ```
3. При необходимости обновите Redis prefix/host и образ в `deployment.yaml`.

---

### Применение и проверка

#### Устанавливаем namespace для kubectl по умолчанию (делается один раз)

```bash
kubectl config set-context --current --namespace=test
```

#### Применение манифестов flow-selection-service

```bash
# ConfigMap — конфигурация сервиса
kubectl apply -f services/flow-selection-service/manifest/configmap.yaml

# Secret — пароли
kubectl apply -f services/flow-selection-service/manifest/secret.yaml

# Deployment — запускаем сам сервис
kubectl apply -f services/flow-selection-service/manifest/deployment.yaml

# Service — создаём доступ внутри кластера
kubectl apply -f services/flow-selection-service/manifest/service.yaml
```

#### Перезапуск flow-selection-service

```bash
kubectl rollout restart deployment flow-selection-service-dsapronov
```

#### Отладка pod flow-selection-service

```bash
# Список подов flow-selection-service
kubectl get pods -l app=flow-selection-service

# Описание пода
kubectl describe pod flow-selection-service-dsapronov-xxxxxxxxxx-yyyyy

# Логи контейнера (если в поде несколько контейнеров, указываем -c)
kubectl logs flow-selection-service-dsapronov-xxxxxxxxxx-yyyyy
```

#### Port-forward

```bash
# Проброс порта на 8080 → порт сервиса 8000
kubectl port-forward svc/flow-selection-service-dsapronov 8080:8000
```

Readiness-проба обращается к `data-service /health/live`; если зависимость недоступна, под останется в состоянии `Unready`.

##### Удаление Deployment flow-selection-service

``` bash
kubectl delete deployment flow-selection-service-dsapronov --ignore-not-found
```

## Перед отправкой MR

- `poetry run ruff check src`
- `poetry run mypy src`
- `poetry run pytest -v`
- `docker compose build flow-selection-service`
- Обновите `README.md` / `CHANGELOG.md`, если изменили API или инфраструктуру.
