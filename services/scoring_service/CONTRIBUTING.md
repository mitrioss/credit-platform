# Структура проекта

Проект состоит из **независимых микросервисов**. Каждый сервис:

- Имеет свою папку: `flow-selection-service/`, `scoring_service/`, `data_service/` (в будущем появятся другие сервисы)
- Содержит `pyproject.toml` с зависимостями
- Имеет собственные `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md`

> 💡 Изменения в одном сервисе **не должны ломать другие**.

---

## Локальный запуск scoring_service

### Требования
- Python ^3.12
- [Poetry](https://python-poetry.org/)

### Настройка

1. Установите зависимости для сервиса:

```bash
cd services/scoring_service
poetry install
```

2. Активируйте виртуальное окружение (опционально):
```bash
poetry env activate
```

После выполнения команда выдаст путь, который нужно выполнить:
```bash
source /ваш-путь-до-проекта/end2end-project/scoring-service/.venv/bin/activate
```

3. Чтобы Uvicorn мог найти модуль приложения, добавьте путь к исходникам в PYTHONPATH:
```bash
export PYTHONPATH="$PWD/src/app"
```
4. Запустите сервис:
```bash
uvicorn service:app --reload
```
5. Или запускайте напрямую через Poetry без ручной активации окружения:
```bash
cd services/scoring_service
export PYTHONPATH="$PWD/src/app"
poetry run uvicorn service:app --reload
```

## Запуск тестов
Для тестирования используется pytest.
Сервис содержит как юнит-тесты, так и интеграционные.

### Запуск всех тестов сервиса
```bash
cd services/scoring_service
export PYTHONPATH="$PWD/src/app"
poetry run pytest -v
```

### Только юнит-тесты:

```bash
cd services/scoring_service
export PYTHONPATH="$PWD/src/app"
poetry run pytest src/tests/unit -v
```

### Только интеграционные тесты:
```bash
cd services/scoring_service
export PYTHONPATH="$PWD/src/app"
poetry run pytest src/tests/integration -v
```

## Локальная проверка кода
Код проверяется с помощью Ruff  и mypy.

### Проверка типов
```bash
cd services/scoring_service
poetry run mypy src
```

### Проверка стиля кода
```bash
cd services/scoring_service
poetry run ruff check src
```

### Автоматическое исправление

```bash
cd services/scoring_service
poetry run ruff check --fix src
```