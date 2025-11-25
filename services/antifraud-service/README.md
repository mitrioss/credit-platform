# Antifraud Service

Микросервис для проверки клиентов признаки мошенничества — применение набора правил для каждого flow_type, которые возвращают результат проверки (passed/rejected) и список причин отказа.

## 📁 Структура проекта

```
antifraud-service/
├─ README.md                    # Описание проекта (этот файл)
├─ CONTRIBUTING.md              # Инструкции по локальному запуску и разработке
├─ Dockerfile                   # Сборка контейнера
└─ src/
	 ├─ tests/                    # unit и integration тесты
     ├─ config/                   # Технические конфиги 
	 └─ app/
			├─ api/                   # FastAPI роутеры и схемы
			├─ config/                # Бизнесовые конфиги
			├─ data_sources/          # протоколы и репозитории доступа данным
			├─ domain/                # модели доменной логики
			├─ external/              # внешние интеграции/клиенты
			├─ services/              # бизнес-логика
			└─ service.py             # Точка входа FastAPI

```

## 🎯 Функционал

- Принятие заявки/профиля и выполнение набора правил для принятия решения.
- Возвращает результат проверки: **`passed`**, **`rejected`** и список с причинами отказа.
- Поддержка конфигурируемых правил (файлы в `src/app/config/rules/`).
- Интеграция с внешними источниками данных (Data Service) через HTTP/clients.

## 🧩 Примеры запросов (curl)

Готовые тестовые примеры и curl-команды находятся в `services/antifraud-service/curl-antifraud-service-examples.md`.

### Пример запроса проверки repeater

```http
POST /api/v1/antifraud/repeater/check
Content-Type: application/json

{
  "phone": "79990000004",
  "current_profile": {
    "age": 27,
    "employment_type": "freelance",
    "has_property": false,
    "monthly_income": 70000
  }
}
```

### Пример ответа

```json
{
  "decision": "rejected",
  "reasons": [
    "There is at least one overdue loan in credit history",
    "There are open loans exceeding maximum allowed duration (>180 days)",
    "Income increased significantly (+133%)"
  ]
}
```

## 🔗 Интеграция с другими сервисами

Data Service: 
 - запрос профиля/истории по телефону.

```
GET {DATA_SERVICE_URL}/api/v1/user-data?phone=<phone>
```

- запрос profile_snapshot по идентификатору:

```
GET {DATA_SERVICE_URL}api/v1/loans/<loan_id>/profile-snapshot
```

При недоступности Data Service сервисов возвращает ошибку 502.

## 📘 Документация API

После запуска сервис предоставляет интерактивную документацию:

```
http://127.0.0.1:8003/docs
```

## 📘 Дополнительно

- Руководство по локальному запуску, docker-compose, тестам, линтингам и вынесено в `services/scoring-service/CONTRIBUTING.md`.
