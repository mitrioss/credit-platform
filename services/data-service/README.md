# Data Service

Микросервис хранит профили пользователей и их кредитную историю, принимает события из `scoring-service` и предоставляет HTTP API для чтения/изменения данных.

## 📁 Структура проекта

```
services/data-service/
├─ README.md                    # Описание проекта (этот файл)
├─ CONTRIBUTING.md              # Инструкции для запуска
├─ Dockerfile                   # Сборка контейнера
├─ alembic.ini                  # Конфигурация Alembic для миграций
├─ manifest/                    # Kubernetes-манифесты
└─ src/
   ├─ tests/                    # unit и integration тесты
   └─ app/
      ├─ api/            # FastAPI роутеры и схемы
      ├─ config/         # Конфигурация приложения
      ├─ data_sources/   # Репозитории и протоколы доступа к данным
      │   ├─ session.py           # Инициализирует движок и фабрику сессий
      │   ├─ alembic/             # Миграции
      │   ├─ models/              # Модели данных
      │   ├─ protocols/           # Protocols для репозиториев
      │   └─ repositories/        # Реализации репозиториев
      ├─ external/       # Внешние интеграции
      ├─ services/       # Бизнес-логика (сервисы)
      └─ service.py      # Точка входа FastAPI

```

## 🎯 Функционал

- Получение данных пользователя по номеру телефона (профиль + история займов)
- Создание и обновление профиля пользователя
- Добавление и обновление записей о кредитах пользователя
- Получение каталога кредитных продуктов, в том числе с фильтрацией по типу флоу (`pioneer`/`repeater`)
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

## 📦 Каталог продуктов

Каталог хранится в таблице `products` и автоматически заполняется дефолтными значениями:
- при запуске сервиса в режиме `debug`;
- в интеграционных тестах (фикстура `async_test_client_with_products`).

```http
GET /api/v1/products?flow_type={flow_type?}
```

Параметр `flow_type` необязательный. Поддерживаемые значения: `pioneer`, `repeater`.  
Запрос без параметров возвращает полный список.

**Ответ:**
```json
[
  {
    "name": "ConsumerLoan",
    "max_amount": 500000,
    "term_days": 365,
    "interest_rate_daily": "1.50"
  },
  {
    "name": "LoyaltyLoan",
    "max_amount": 100000,
    "term_days": 90,
    "interest_rate_daily": "4.30"
  }
]
```

При передаче некорректного `flow_type` сервис вернёт ошибку `422`.

## 📝 Пример ошибок

- 404 — пользователь не найден
- 422 — ошибка валидации данных
- 500 - ошибка сервера

## 📡 Kafka Consumer
- Подключается при старте FastAPI (через `lifespan`)
- Подписывается на топик `scoring_results`
- Обрабатывает два типа событий:
  - **`pioneer_accepted`** → создаёт или обновляет профиль и добавляет первую запись истории
  - **`repeater_accepted`** → добавляет новую запись в историю
- Проверяет `version` сообщения:
  - Если версия не `1`, сообщение игнорируется
- При ошибке JSON — логирует и пропускает
- При ошибке обработки — **не коммитит offset**, сообщение придёт повторно
- При успешной обработке — коммитит offset (`await consumer.commit()`)

---

## 🔄 Примеры Kafka сообщений

### 🟢 `pioneer_accepted`
```json
{
  "version": 1,
  "occurred_at": "2025-01-15T12:30:45.123Z",
  "phone": "79123456789",
  "event": "pioneer_accepted",
  "profile": {
    "age": 25,
    "monthly_income": 35000,
    "employment_type": "full_time",
    "has_property": false
  },
  "history_entry": {
    "loan_id": "loan_79123456789_20250115123045",
    "product_name": "StarterLoan",
    "amount": 30000,
    "issue_date": "2025-01-15",
    "term_days": 90,
    "interest_rate_daily": "0.5",
    "status": "open",
    "close_date": null
  }
}
```

## 🧠 Идемпотентность и коммиты

- Перед добавлением записи проверяется наличие `loan_id`:
  ```python
  if existing_loan.loan_id == new_loan.loan_id:
  ```
- Если запись существует — событие игнорируется, но offset фиксируется  
  → Kafka не отправит это сообщение повторно.
- Если произошла ошибка обработки — offset не коммитится  
  → Kafka отправит сообщение снова после перезапуска Consumer’а.

## 🔧 Конфигурация Kafka

В файле `src/app/config/dev.yaml`:

```yaml
kafka:
  host: "0.0.0.0"
  port: 9092
  session_timeout_ms: 10000
  retry_timeout_ms: 2000
  topic: "scoring_results"
  group_id: data-service-group
```

## ⚙️ Технологии

- FastAPI, Pydantic, SQLAlchemy (async) + PostgreSQL.
- Kafka (AIOKafkaProducer/Consumer).
- Pytest (unit + integration), Ruff, mypy.

## 📘 Дополнительно

- Инструкции по локальному запуску, docker-compose, тестам и развёртыванию Kubernetes находятся в `services/data-service/CONTRIBUTING.md`.
- Там же — гайды по Alembic-миграциям и чек-лист перед merge request.
