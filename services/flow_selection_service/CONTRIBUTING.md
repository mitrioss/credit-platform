# Структура проекта

Проект состоит из **независимых микросервисов**. Каждый сервис:

- Имеет свою папку: `flow-selection_service/`, `scoring_service/`, `data_service/` (в будущем появятся другин сервисы)
- Содержит `pyproject.toml` с зависимостями
- Имеет собственные `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md`

> 💡 Изменения в одном сервисе **не должны ломать другие**.

---

## Локальный запуск flow-selection-service

### Требования
- Python ^3.12
- [Poetry](https://python-poetry.org/)

### Настройка

1. Установите зависимости для нужного сервиса:

```bash
cd services/flow_selection_service
poetry install
```

2. Активируйте виртуальное окружение:

```bash
poetry env activate
```
3. После выполнения команда выдаст путь, который нужно выполнить:

```bash
source /ваш-путь-до-проекта/end2end-project/flow-selection-service/.venv/bin/activate
```

4. Чтобы Uvicorn мог найти модуль service, добавьте путь к исходникам в PYTHONPATH
```bash
export PYTHONPATH="$PWD/src/app"
```
5. Запустите сервис:

```bash
uvicorn service:app --reload
```

6. Или вместо действий 2, 3, 4, 5  (ручной активации) можно запускать команды через Poetry напрямую:
```bash
export PYTHONPATH="$PWD/src/app"
poetry run uvicorn service:app --reload
```

## Запуск тестов

Для тестирования используется **pytest**.
У сервиса есть как юнит-тесты, так и интеграционные.

### Запуск всех тестов сервиса
```bash
cd services/flow_selection_service
export PYTHONPATH="$PWD/src/app"
poetry run pytest -v
```

### Только юнит-тесты:
```bash
cd services/flow_selection_service
export PYTHONPATH="$PWD/src/app"
poetry run pytest src/tests/unit -v
```

### Только интеграционные тесты:
```bash
cd services/flow_selection_service
export PYTHONPATH="$PWD/src/app"
poetry run pytest src/tests/integration -v
```

## Локальная проверка кода
Код можно проверить с помощью **Ruff** (лinter + formatter) и **mypy** (статическая типизация).

### Проверка типов
```bash
poetry run mypy src
```

### Проверка стиля кода
```bash
poetry run ruff check src
```

### Автоматическое исправление (форматирование, сортировка импортов и др.)
```bash
poetry run ruff check --fix src
poetry run ruff format src
```