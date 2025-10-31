## В README есть примеры запросов на каждый endpoint

# Локальный запуск data-service

## Требования

- Python ^3.12
- [Poetry](https://python-poetry.org/)

## Проверка окружения

Убедитесь, что у вас установлены все необходимые компоненты:
```bash
python --version  # Должен быть 3.12 или выше
poetry --version
```

## Настройка

## Миграции через Alembic

Ниже — шаги для работы с миграциями через Alembic (создание и применение миграций) для `data-service`.

1) Запуск PostgreSQL (локально с Docker, если у вас нет СУБД):

```bash
# Запускает контейнер Postgres и pgAdmin в фоне
docker compose up -d
```

2) Установите переменные окружения (в директории `services/data-service`):

```bash
cd services/data-service
export DATABASE_URL=postgresql+asyncpg://shift_user:shift_password@localhost:5432/data_service
```

3) Применение миграций:

```bash
poetry run alembic upgrade head
```

### Есть два способа запуска сервиса:

#### Способ 1: Быстрый старт через Poetry

1. Установите зависимости в корне проекта:

```bash
cd /путь/к/end2end-project  # перейдите в корень проекта
poetry install
```

2. Переходим в директорию микросервиса
```bash
cd services/data-service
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
export PYTHONPATH="$PWD/services/data-service/src"
# DATABASE_URL если не настроили в alembic
export DATABASE_URL=postgresql+asyncpg://shift_user:shift_password@localhost:5432/data_service
```

4. Запустите сервис:

```bash
python services/data-service/src/app/service.py -c services/data-service/src/app/config/dev.yaml
```

### Проверка работоспособности

После запуска проверьте:
1. Swagger UI доступен по адресу: http://localhost:8002/docs

## Запуск тестов

Для тестирования используется **pytest**.
У сервиса есть как юнит-тесты, так и интеграционные.

## Настройка
1. Переходим в директорию микросервиса
```bash
cd services/data-service
```

2.  Настройте переменные окружения:

```bash
export PYTHONPATH="$PWD/src"
export DATABASE_URL_TESTS="postgresql+asyncpg://test_user:test_password@localhost:5433/test_data_service"
```

## Запуск всех тестов сервиса
```bash
poetry run pytest -v
```

## Только юнит-тесты:
```bash
poetry run pytest src/tests/unit -v
```

## Только интеграционные тесты:
```bash
poetry run pytest src/tests/integration -v
```

# Локальная проверка кода
Код можно проверить с помощью **Ruff** (linter + formatter) и **mypy** (статическая типизация).

## Проверка типов
```bash
cd services/data-service
poetry run mypy src
```

## Проверка стиля кода
```bash
cd services/data-service
poetry run ruff check src
```

## Автоматическое исправление (форматирование, сортировка импортов и др.)
```bash
cd services/data-service
poetry run ruff check --fix src
```