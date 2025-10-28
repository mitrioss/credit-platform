# Data Service

Микросервис для хранения и управления пользовательскими профилями и историей кредитных продуктов.

## Структура проекта

```
services/data-service/
├── src/
│   └── app/                # Основной код приложения
│       ├── api/            # FastAPI роутеры и схемы
│       ├── data_sources/   # Репозитории и протоколы доступа к данным
│       ├── services/       # Бизнес-логика (сервисы)
│       └── service.py      # Точка входа FastAPI
│
│   └── tests/              # Тесты (unit и integration)
│
├── pyproject.toml          # Зависимости и настройки Poetry
├── README.md               # Описание сервиса
├── CONTRIBUTING.md         # Гайд для запуска сервиса
```

## 🎯 Функционал

- Получение данных пользователя по номеру телефона (профиль + история займов)
- Создание и обновление профиля пользователя
- Добавление и обновление записей о кредитах пользователя
- Проверка на дублирование записей займа
- Валидация входных данных через Pydantic-схемы
- Обработка ошибок: пользователь не найден, конфликт данных (дубликат займа)

## 🧩 Примеры данных

При запуске сервиса база данных автоматически заполняется тестовыми данными.

Для тестирования можно использовать следующие данные:
### GET запрос на /user-data:
 - 1 профиль пользователя - ```phone: 79990000001```
 - 2 профиль пользователя - ```phone: 79990000002```
 - 3 профиль пользователя - ```phone: 79990000003```

### PUT запрос на /user-data:
- Добавление нового профиля пользователя
```json
{
  "phone": "79990000004",
  "profile": {
    "age": 26,
    "monthly_income": 100000000,
    "employment_type": "full_time",
    "has_property": true
  },
  "loan_entry": {
    "loan_id": "loan_20251020_001",
    "product_name": "MicroLoan",
    "amount": 3000000,
    "issue_date": "2025-10-20",
    "term_days": 1,
    "status": "open",
    "close_date": null
  }
}
```

- Обновление данных профиля, которые добавили в первом запросе
```json
{
  "phone": "79990000004",
  "profile": {
    "age": 28,
    "monthly_income": 9500000,
    "employment_type": "full_time",
    "has_property": false
  }
}
```

- Обновление данных кредита, которые добавили в первом запросе
```json
{
  "phone": "79990000004",
  "loan_entry": {
    "loan_id": "loan_20251020_001",
    "status": "closed",
    "close_date": "2025-10-21"
  }
}
```

- Обновление данных профиля и кредита, которые добавили в первом запросе
```json
{
  "phone": "79990000004",
  "profile": {
    "age": 30,
    "monthly_income": 15500000,
    "employment_type": "full_time",
    "has_property": true
  },
  "loan_entry": {
    "loan_id": "loan_20251020_001",
    "status": "open",
    "close_date": null
  }
}
```

## 📥 Получить данные пользователя

```http
GET /api/v1/user-data/phone={phone}
```
**Ответ:**
```json
{
  "phone": "79990000001",
  "profile": {
    "age": 25,
    "monthly_income": 50000,
    "employment_type": "full_time",
    "has_property": false
  },
  "history": [
    {
      "loan_id": "loan_20250101_001",
      "product_name": "MicroLoan",
      "amount": 1000000,
      "issue_date": "2025-01-01",
      "term_days": 30,
      "status": "open",
      "close_date": null
    },
    {
      "loan_id": "loan_20250215_002",
      "product_name": "PrimeCredit",
      "amount": 5000000,
      "issue_date": "2025-02-15",
      "term_days": 90,
      "status": "closed",
      "close_date": "2025-05-15"
    }
  ]
}
```

## 📥 Создать или обновить данные пользователя

```http
PUT /api/v1/user-data
Content-Type: application/json
{
  "phone": "79990000001",
  "profile": {
    "age": 26,
    "monthly_income": 100000000,
    "employment_type": "full_time",
    "has_property": true
  },
  "loan_entry": {
    "loan_id": "loan_20251020_001",
    "product_name": "MicroLoan",
    "amount": 3000000,
    "issue_date": "2025-10-20",
    "term_days": 1,
    "status": "open",
    "close_date": null
  }
}
```

**Ответ:**
```json
{
  "message": "Success"
}
```

- Можно передать `profile`, `loan_entry` или оба поля.
- Если профиль не существует — будет создан.
- Если loan_entry с таким `loan_id` уже есть — будет ошибка.

## 📝 Пример ошибок

- 404 — пользователь не найден
- 409 — дублирование записи займа
- 422 — ошибка валидации данных
- 500 - ошибка сервера
## ⚙️ Технологии

- Python 3.12+
- FastAPI
- Pydantic
- In-memory репозиторий
