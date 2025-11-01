# Flow Selection Service

Микросервис для определения типа клиента по номеру телефона и возврата списка доступных кредитных продуктов.

## 🎯 Функционал

- Принимает POST-запрос с номером телефона.
- Определяет тип клиента:
  - **`pioneer`** — новый клиент → возвращает список кредитных продуктов для `pioneer`.
  - **`repeater`** — повторный клиент → возвращает список кредитных продуктов для `repeater`.
- Кэширует кредитные продукты в Redis, чтобы не запрашивать данные каждый раз у Data Service.

## 🔗 Интеграция с Data Service

- Flow Selection Service запрашивает информацию о пользователе у отдельного микросервиса **Data Service** и использует полученные данные для принятия решения о наборе доступных продуктов.
- При отсутствии кредитных продуктов в кэше сервис обращается к эндпоинту `GET /api/v1/products?flow_type=<pioneer|repeater>` и сохраняет ответ в Redis на время TTL.
- Конфигурация:
  - `data_service_url` — базовый URL Data Service.
  - `timeout` — таймаут HTTP-запросов в секундах.
  - `retries` / `retry_delay` — поведение повторных попыток при обращении к API Data Service.
  - `redis.host` / `redis.port` — параметры подключения к Redis.
  - `redis.ttl` — длительность хранения данных.

Пример ожиданий при вызове: сервис делает GET-запрос `GET {DATA_SERVICE_URL}/api/v1/user-data?phone=79123456789` и ожидает структуру профиля, определённую в схеме Data Service. При отсутствии данных (404) клиент считается новым (`pioneer`).

### ⚠️ Поведение при ошибках

- Если Data Service возвращает ошибку или недоступен, Flow Selection Service вернёт ошибку уровня шлюза (502/500). Логи содержат подробности ошибки для дальнейшей диагностики.
- Если Redis недоступен, запросы к каталогу продуктов продолжат работать напрямую через Data Service, кэширование пропускается.

## 📥 Запрос

```http
POST /api/v1/products/
Content-Type: application/json

{
  "phone": "79123456789"
}
```

## 📤 Ответ

```json
{
  "flow_type": "pioneer",
  "available_products": [
    {
      "name": "ConsumerLoan",
      "max_amount": 500000,
      "term_days": 365,
      "interest_rate_daily": "1.5"
    },
    {
      "name": "QuickMoney",
      "max_amount": 200000,
      "term_days": 180,
      "interest_rate_daily": "2.0"
    }
  ]
}
```


## Документация 

После запуска сервис предоставляет интерактивную документацию API:

```
http://127.0.0.1:8000/docs
```

## ⚙️ Конфигурация и запуск

- Настройки сервиса лежат в `src/app/config/dev.yaml` (локально) и `test.yaml` (для тестов).
- В docker-compose добавлен контейнер `redis`, достаточно выполнить `docker compose up -d`.

## 🧪 Тесты

- Юнит-тесты сервиса: `poetry run pytest src/tests/unit`.
- Интеграционные тесты API: `poetry run pytest src/tests/integration`.
