# Структура проекта

Проект состоит из **независимых микросервисов**. Каждый сервис:

- Имеет свою папку: `flow-selection-service/`, `scoring-service/`, `data-service/` (в будущем появятся другин сервисы)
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
cd flow-selection-service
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

4. Запустите сервис:

```bash
uvicorn service:app --reload
```

5. Или вместо действий 2, 3, 4  (ручной активации) можно запускать команды через Poetry напрямую:
```bash
poetry run uvicorn service:app --reload
```