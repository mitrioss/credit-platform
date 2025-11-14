# Тестовые HTTP-запросы для data-service

Этот файл содержит готовые curl-команды для ручного тестирования data-service.
Команды можно копировать и использовать при локальной разработке или при работе через kubectl port-forward.

## Как использовать

1. Запусти сервис локально или сделай port-forward:

```bash
kubectl port-forward svc/data-service-dsapronov 8082:8002
```

2. Выполняй команды ниже прямо в терминале.

3. Все запросы обращаются к:

```bash
http://localhost:8082
```

## Тестовые номера телефонов

79990000001 — существующий пользователь №1

79990000002 — существующий пользователь №2

79990000003 — существующий пользователь №3

79990000004 — новый пользователь для тестов PUT/UPDATE

## GET /api/v1/products

1. Получить все кредитные продукты

```bash
curl -X 'GET' \
  'http://localhost:8082/api/v1/products' \
  -H 'accept: application/json'
```

2. Получить кредитные продукты только repeater'a

```bash
curl -X 'GET' \
  'http://localhost:8082/api/v1/products?flow_type=repeater' \
  -H 'accept: application/json'
```

3. Получить кредитные продукты pioneer'a

```bash
curl -X 'GET' \
  'http://localhost:8082/api/v1/products?flow_type=pioneer' \
  -H 'accept: application/json'
```

## GET api/v1/user-data

1. Получить данные пользователя с номером телефона 79990000001

```bash
curl -X 'GET' \
  'http://localhost:8082/api/v1/user-data?phone=79990000001' \
  -H 'accept: application/json'
```

2. Получить данные пользователя с номером телефона 79990000002

```bash
curl -X 'GET' \
  'http://localhost:8082/api/v1/user-data?phone=79990000002' \
  -H 'accept: application/json'
```

3. Получить данные пользователя с номером телефона 79990000003

```bash
curl -X 'GET' \
  'http://localhost:8082/api/v1/user-data?phone=79990000004' \
  -H 'accept: application/json'
```

## PUT api/v1/user-data

1. Cоздать новый профиль + новый кредит для пользователя 79990000004

```bash
curl -X PUT \
  'http://localhost:8082/api/v1/user-data' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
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
      "interest_rate_daily": 0.5,
      "status": "open",
      "close_date": null
    }
  }'
```

2. Обновить только профиль пользователя 79990000004

```bash
curl -X PUT \
  'http://localhost:8082/api/v1/user-data' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "phone": "79990000004",
    "profile": {
      "age": 28,
      "monthly_income": 9500000,
      "employment_type": "full_time",
      "has_property": false
    }
  }'
```

3. Обновить только кредит пользователя 79990000004

```bash
curl -X PUT \
  'http://localhost:8082/api/v1/user-data' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "phone": "79990000004",
    "loan_entry": {
      "loan_id": "loan_20251020_001",
      "status": "closed",
      "close_date": "2025-10-21"
    }
  }'
```

4. Обновить профиль И кредит одновременно (79990000004)

```bash
curl -X PUT \
  'http://localhost:8082/api/v1/user-data' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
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
  }'
```