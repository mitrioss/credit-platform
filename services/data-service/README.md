# Data Service

Микросервис хранит профили пользователей и их кредитную историю, принимает события из `scoring-service` и предоставляет HTTP API для чтения/изменения данных. Используется `flow-selection-service` и `antifraud-service` для получения профилей, истории и snapshot'ов.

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
- Получение snapshot профиля по `loan_id` (используется antifraud-service)
- Проверка на дублирование записей займа
- Валидация входных данных через Pydantic-схемы
- Обработка ошибок (404/422/500)

## 🧩 Примеры запросов

Готовые тестовые данные, JSON-примеры и curl-команды находятся в

`services/data-service/curl-data-service-examples.md`

Файл содержит:
- примеры GET /user-data  
- примеры PUT /user-data  
- тестовые номера телефонов  
- примеры GET /products  

### 📥 Получить данные пользователя

```http
GET /api/v1/user-data?phone={phone}
```


### 📥 Создать или обновить данные пользователя

```http
PUT /api/v1/user-data
```

- Можно передать `profile`, `loan_entry` или оба поля.
- Если профиль не существует — будет создан.
- Для обновление loan_entry нужно пределать `loan_id`, `status`, `close_date`
- Если loan_entry с таким `loan_id` уже есть — loan_entry будет пропущен

### 📦 Каталог продуктов

Каталог хранится в таблице `products` и автоматически заполняется дефолтными значениями:
- при запуске сервиса в режиме `debug`;
- в интеграционных тестах (фикстура `async_test_client_with_products`).

```http
GET /api/v1/products?flow_type={flow_type?}
```

Параметр `flow_type` необязательный. Поддерживаемые значения: `pioneer`, `repeater`.  
Запрос без параметров возвращает полный список.

### 📥 Snapshot профиля по займу (для antifraud-service)

```http
GET /api/v1/loans/{loan_id}/profile-snapshot
```

Возвращает профиль пользователя на момент выдачи займа.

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

## 🔗 Взаимодействие с сервисами

- `scoring-service` → публикует события в Kafka (`scoring_results`), которые обрабатываются консюмером data-service.
- `flow-selection-service` → читает каталог продуктов через `/api/v1/products?flow_type=...`.
- `antifraud-service` → читает профиль/историю через `/api/v1/user-data?phone=...` и snapshot профиля по займу через `/api/v1/loans/{loan_id}/profile-snapshot` (base URL в `docker-compose`: `http://data-service:8002`).

## Документация 

После запуска сервис предоставляет интерактивную документацию API:

```
http://127.0.0.1:8002/docs
```

## 📘 Дополнительно

- Инструкции по локальному запуску, docker-compose, тестам и развёртыванию Kubernetes находятся в `services/data-service/CONTRIBUTING.md`.
- Там же — гайды по Alembic-миграциям и чек-лист перед merge request.
