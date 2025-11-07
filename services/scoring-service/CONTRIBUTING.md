# Локальный запуск scoring-service

## Требования
- Python ^3.12
- [Poetry](https://python-poetry.org/)
- Docker + Docker Compose (Kafka, PostgreSQL, Redis, сервисы-партнёры)

## Проверка окружения

Убедитесь, что у вас установлены все необходимые компоненты:
```bash
python --version  # Должен быть 3.12 или выше
poetry --version
docker compose version
```

## Быстрый старт через docker-compose

В корне репозитория `docker-compose.yml` собирает образ `scoring-service` (см. `services/scoring-service/Dockerfile`) и поднимает окружение:
- Kafka (`kafka:29092` внутри сети, `localhost:9092` с хоста)
- Data Service (`http://data-service:8002`) и Redis
- PostgreSQL + миграции

```bash
docker compose up -d kafka kafka-ui redis postgres data-service scoring-service
```

> Сервис внутри compose слушает `0.0.0.0:8001`. Для локального запуска вне Docker используйте `localhost:8001`, но переопределите `CONFIG_FILE`, чтобы hostnames указывали на `localhost`.

## Настройка

### Есть два способа запуска сервиса:

#### Способ 1: Быстрый старт через Poetry

1. Установите зависимости в корне проекта:

```bash
cd /путь/к/end2end-project  # перейдите в корень проекта
poetry install
```

2. Переходим в директорию микросервиса
```bash
cd services/scoring-service
```

3. Настройте переменные окружения:

```bash
export PYTHONPATH="$PWD/src"
```

4. Запустите сервис:
```bash
poetry run python src/app/service.py -c src/app/config/dev.yaml
```

#### Способ 2: Через активацию виртуального окружения

1. Установите зависимости:

```bash
cd /путь/к/end2end-project
poetry install  

```
2. Активируйте виртуальное окружение:

```bash
poetry env activate # Выведет команду для активации окружения
source /ваш-путь-до-проекта/end2end-project/.venv/bin/activate
```

3. Настройте переменные окружения:

```bash
export PYTHONPATH="$PWD/services/scoring-service/src"
```

4. Запустите сервис:

```bash
poetry run python src/app/service.py -c src/app/config/dev.yaml
```

> Для обращений к Data Service/Kafka вне docker-compose обновите `src/app/config/dev.yaml`, указав `data_service_url: http://localhost:8002` и Kafka `host: "localhost"` / `port: 9092`.

## Запуск из Docker-образа

1. Соберите образ:
```bash
docker compose build scoring-service
```
2. Запустите только этот контейнер (инфраструктура должна работать):
```bash
docker compose up scoring-service
```
3. Для отладки можно выполнить:
```bash
docker compose run --rm scoring-service python services/scoring-service/src/app/service.py -c services/scoring-service/src/app/config/dev.yaml
```

### Проверка работоспособности

После запуска проверьте:
1. Swagger UI доступен по адресу: http://localhost:8001/docs

## Запуск тестов
Для тестирования используется pytest.
Сервис содержит как юнит-тесты, так и интеграционные.

### Настройка

1. Перейдите в нужную директорию
```bash
cd services/scoring-service
```

2.  Активируйте виртуальное окружение:

```bash
export PYTHONPATH="$PWD/src"
```

### Запуск всех тестов сервиса
```bash
poetry run pytest -v
```

### Только юнит-тесты:

```bash
poetry run pytest src/tests/unit -v
```

### Только интеграционные тесты:
```bash
poetry run pytest src/tests/integration -v
```

## Локальная проверка кода
Код проверяется с помощью Ruff  и mypy.

### Проверка типов
```bash
cd services/scoring-service
poetry run mypy src
```

### Проверка стиля кода
```bash
cd services/scoring-service
poetry run ruff check src
```

### Автоматическое исправление

```bash
cd services/scoring-service
poetry run ruff check --fix src
```

## Перед отправкой MR
- `poetry run ruff check src`
- `poetry run mypy src`
- `poetry run pytest -v`
- `docker compose build scoring-service`
- При изменении API/инфры обновите корневой `README.md` и `CHANGELOG.md`.
