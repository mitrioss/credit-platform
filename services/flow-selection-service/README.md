# Flow Selection Service

Микросервис для определения типа клиента по номеру телефона и возврата списка доступных кредитных продуктов.

## 📁 Структура проекта

```
flow-selection-service/
├─ README.md                    # Описание проекта (этот файл)
├─ CONTRIBUTING.md              # Инструкции для запуска
├─ Dockerfile                   # Сборка контейнера
├─ manifest/                    # Kubernetes-манифесты
└─ src/
   ├─ tests/                    # unit и integration тесты
   └─ app/
      ├─ api/            # FastAPI роутеры и схемы
      ├─ clients/        # HTTP-клиенты внешних сервисов
      ├─ config/         # Конфигурация приложения
      ├─ data_sources/       # протоколы и репозитории доступа к данным
      ├─ external/       # Внешние интеграции
      ├─ services/           # бизнес-логика
      └─ service.py      # Точка входа FastAPI

```

## 🎯 Функционал

- Принимает POST-запрос с номером телефона.
- Определяет тип клиента:
  - **`pioneer`** — новый клиент → возвращает список кредитных продуктов для `pioneer`.
  - **`repeater`** — повторный клиент → возвращает список кредитных продуктов для `repeater`.
- Кэширует кредитные продукты в Redis, чтобы не запрашивать данные каждый раз у Data Service.

## 🧩 Примеры запросов (curl)

Готовые тестовые данные, JSON-примеры и curl-команды находятся в

`services/flow-selection-service/curl-flow-selection-examples.md`

Файл содержит:
- пример запроса для определения типа клиента
- пример получения продуктов через этот сервис
- примеры для pioneer и repeater

### 📥 Запрос для получения кредитных продуктов

```http
POST /api/v1/products/
Content-Type: application/json

{
  "phone": "79123456789"
}
```

## 🔗 Интеграция с Data Service

Flow Selection Service делает запрос:

```
GET {DATA_SERVICE_URL}/api/v1/user-data?phone=<phone>
```

Если Data Service вернул 404 → пользователь считается *новым* (`pioneer`).  
Если профиль найден → клиент считается *repeater*.

Кэш Redis хранит:
```
redis_prefix:products:<flow_type>
```

### Поведение при ошибках

- Ошибка Data Service → 502/500.
- Ошибка Redis → сервис работает, но кэширование отключается.
- Таймауты/ретраи задаются в конфиге.

## Документация 

После запуска сервис предоставляет интерактивную документацию API:

```
http://127.0.0.1:8000/docs
```

## 📘 Дополнительно

- Все инструкции по локальному запуску, docker-compose, тестам и Kubernetes собраны в `services/flow-selection-service/CONTRIBUTING.md`.
