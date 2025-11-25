# Scoring Service

Микросервис для скоринга **новых (pioneer)** и **повторных (repeater)** клиентов. Перед расчётом скоринг вызывает antifraud-service и, при успешной проверке, подбирает подходящий кредитный продукт.

## 📁 Структура проекта

```text
scoring-service/
├─ README.md                    # Описание проекта (этот файл)
├─ CONTRIBUTING.md              # Инструкции для запуска
├─ Dockerfile                   # Сборка контейнера
├─ manifest/                    # Kubernetes-манифесты
├─ src/
   ├─ tests/                    # unit и integration тесты
   ├─ config/                   # Технические конфиги 
   └─ app/
      ├─ api/            # FastAPI роутеры и схемы
      ├─ config/         # Бизнесовые конфиги
      ├─ data_sources/   # протоколы и репозитории доступа к данным
      ├─ domain/         # доменные сущности (loan_record)
      ├─ external/       # Внешние интеграции (Redis, Клиенты)
      ├─ services/       # бизнес-логика скоринга
      └─ service.py      # Точка входа FastAPI
```

Примечание: при старте приложения локальная/тестовая база данных автоматически заполняется тестовыми данными (пользователями).

## 🎯 Функционал

- Принимает POST-запрос с данными пользователя и списком продуктов.
- Скоринг новых клиентов (pioneer):
  - Проверяет на немедленный отказ:
    - Возраст меньше 18
    - Ежемесячный доход
    - Статус занятости
  - Оценивает пользователя по правилам:
    - Возраст
    - Доход (в рублях → конвертируется в копейки)
    - Тип занятости (`freelance`, `full_time`, `unemployed`)
    - Наличие недвижимости
  - Начисляет баллы и определяет уровень продукта:
    - **5–6 баллов** → `MicroLoan`
    - **7–8 баллов** → `QuickMoney`
    - **9+ баллов** → `ConsumerLoan`
  - Перед скорингом вызывает `antifraud-service`; при `rejected` сразу возвращает отказ.
  - Возвращает **лучший подходящий продукт** из переданного списка.
  - При **одобрении** сохраняет профиль пользователя и добавляет запись о кредите в локальное хранилище (в памяти).
  - При **отказе** — профиль не сохраняется.
- Скоринг повторных клиентов (repeater):
  - Ищет пользователя в репозитории по телефону.
  - Проверяет на немедленный отказ:
    - Возраст меньше 18
    - просроченные кредиты или открытые кредиты старше 180 дней.
  - Оценивает пользователя по правилам:
    - Возраст
    - Доход (в рублях → конвертируется в копейки)
    - Тип занятости (`freelance`, `full_time`, `unemployed`)
    - Наличие недвижимости
    - Сумма последнего кредита
    - "Возраст" истории
  - Начисляет баллы и определяет уровень продукта:
    - **6–7 баллов** → `LoyaltyLoan`
    - **8–9 баллов** → `AdvantagePlus`
    - **10+ баллов** → `PrimeCredit`
  - Перед скорингом вызывает `antifraud-service`; при `rejected` сразу возвращает отказ.
  - При **одобрении** добавляет запись о кредите в локальное хранилище (в памяти).
  - При отказе — никаких изменений в репозитории нет.

## 🔗 Внешние зависимости

- **Data Service** — HTTP-клиент получает профиль и историю (base URL в `src/config/dev.yaml`: `http://data-service:8002`).
- **Antifraud Service** — предварительная проверка заявок (base URL в `src/config/dev.yaml`: `http://antifraud-service:8003`; при недоступности возвращается `502`).

## 🧩 Примеры запросов (curl)

Готовые тестовые данные, JSON-примеры и curl-команды находятся в
`services/scoring-service/curl-scoring-service-examples.md`

Файл содержит:
- запросы `POST /scoring/pioneer`
- запросы `POST /scoring/repeater`
- примеры успешных и ошибочных сценариев

### 📥 Запрос для нового клиента

```http
POST /api/v1/scoring/pioneer
Content-Type: application/json

{
  "user": {
    "phone": "79123456789",
    "age": 30,
    "monthly_income": 10000000,
    "employment_type": "full_time",
    "has_property": true
  },
  "products": [
    {
      "name": "MicroLoan",
      "max_amount": 50000000,
      "term_days": 180,
      "interest_rate_daily": "0.5"
    },
    {
      "name": "ConsumerLoan",
      "max_amount": 2000000,
      "term_days": 1800,
      "interest_rate_daily": "0.3"
    }
  ]
}
```

## 📥 Запрос для повторного клиента

```http
POST /api/v1/scoring/repeater
Content-Type: application/json

{
  "phone": "79990000002",
  "products": [
    {
      "name": "LoyaltyLoan", 
      "max_amount": 5000000, 
      "term_days": 60, 
      "interest_rate_daily": 1.8
    },
    {
      "name": "AdvantagePlus", 
      "max_amount": 12000000, 
      "term_days": 90, 
      "interest_rate_daily": 1.6
    },
    {
      "name": "PrimeCredit", 
      "max_amount": 1500000, 
      "term_days": 120, 
      "interest_rate_daily": 1.4
    }
  ]
}
```

## 💬 Kafka-интеграция

### 🔧 Конфигурация Kafka

Все параметры Kafka задаются в `src/app/config/dev.yaml`:

```yaml
kafka:
  host: "0.0.0.0"
  port: 9092
  timeout_ms: 2000
  topic: "scoring_results"
```

---

### 🏭 Отправка сообщений

Отправка событий реализована через `KafkaProducer` (в `app/external/kafka/producer.py`):

```python
await self.producer.send(event, key=user.phone)
```

- `event` — JSON словарь, сгенерированный `EventFactory`
- `key` — номер телефона клиента (Kafka гарантирует порядок сообщений с одинаковым ключом)
- при ошибке публикации — сообщение логируется, но скоринг возвращает `200 OK`

---

### 🔄 Типы событий

| Тип | Когда используется | Что содержит |
|-----|--------------------|--------------|
| `pioneer_accepted` | Новый клиент одобрен | `profile`, `history_entry` |
| `repeater_accepted` | Повторный клиент одобрен | только `history_entry` |

Оба события включают:
- `version` (текущая версия схемы — `1`)
- `occurred_at` (UTC ISO8601)
- `loan_id` (уникальный идентификатор займа)


## 🧩 Пример Kafka-сообщения

```json
{
  "version": 1,
  "occurred_at": "2025-01-15T12:30:45.123Z",
  "phone": "79990000001",
  "event": "pioneer_accepted",
  "profile": {
    "age": 25,
    "monthly_income": 50000,
    "employment_type": "full_time",
    "has_property": true
  },
  "history_entry": {
    "loan_id": "loan_79990000001_20250115123045",
    "product_name": "MicroLoan",
    "amount": 500000,
    "issue_date": "2025-01-15",
    "term_days": 90,
    "interest_rate_daily": "0.5",
    "status": "open",
    "close_date": null
  }
}
```

## Документация 

После запуска сервис предоставляет интерактивную документацию API:

```
http://127.0.0.1:8001/docs
```

## 📘 Дополнительно

- Руководство по локальному запуску, docker-compose, тестам, линтингам и Kubernetes вынесено в `services/scoring-service/CONTRIBUTING.md`.
