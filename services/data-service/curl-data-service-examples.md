# Тестовые HTTP-запросы для data-service

Этот файл содержит готовые curl-команды для ручного тестирования data-service.
Команды можно копировать и использовать при локальной разработке или при работе через kubectl port-forward.

## Как использовать

1. Запусти сервис локально или сделай port-forward:

```bash
kubectl port-forward svc/data-service-dsapronov 8002:8002
```

2. Выполняй команды ниже прямо в терминале.

3. Все запросы обращаются к:

```bash
http://localhost:8002
```

## Тестовые данные

79990000001 — существующий пользователь №1, который проходит antifraud и scoring

79990000002 — существующий пользователь №2, который проходит antifraud и не проходит scoring

79990000003 — существующий пользователь №3, который не проходит antifraud по B1-B3

79990000004 — существующий пользователь №4, который не проходит antifraud по R1-R3

## Json для Swagger

## Curl

### PUT api/v1/user-data

1. Cоздать новый профиль + новый кредит для пользователя 79990000005

```json
{
    "phone": "79990000005",
    "profile": {
      "age": 26,
      "monthly_income": 100000000,
      "employment_type": "full_time",
      "has_property": true
    },
    "loan_entry": {
      "loan_id": "loan_20251020_002",
      "product_name": "MicroLoan",
      "amount": 3000000,
      "issue_date": "2025-10-20",
      "term_days": 1,
      "interest_rate_daily": 0.5,
      "status": "open",
      "close_date": null
    }
  }
```

2. Обновить только профиль пользователя 79990000005

```json
{
    "phone": "79990000005",
    "profile": {
      "age": 28,
      "monthly_income": 9500000,
      "employment_type": "full_time",
      "has_property": false
    }
  }
```

3. Обновить только кредит пользователя 79990000005

```json
{
    "phone": "79990000005",
    "loan_entry": {
      "loan_id": "loan_20251020_002",
      "status": "closed",
      "close_date": "2025-10-21"
    }
  }
```

4. Обновить профиль И кредит одновременно (79990000005)

```json
{
    "phone": "79990000005",
    "profile": {
      "age": 30,
      "monthly_income": 15500000,
      "employment_type": "full_time",
      "has_property": true
    },
    "loan_entry": {
      "loan_id": "loan_20251020_002",
      "status": "open",
      "close_date": null
    }
  }
```

### GET /api/v1/products

1. Получить все кредитные продукты

```bash
curl -X 'GET' \
  'http://localhost:8002/api/v1/products' \
  -H 'accept: application/json'
```

2. Получить кредитные продукты только repeater'a

```bash
curl -X 'GET' \
  'http://localhost:8002/api/v1/products?flow_type=repeater' \
  -H 'accept: application/json'
```

3. Получить кредитные продукты pioneer'a

```bash
curl -X 'GET' \
  'http://localhost:8002/api/v1/products?flow_type=pioneer' \
  -H 'accept: application/json'
```

### GET api/v1/user-data

1. Получить данные пользователя с номером телефона 79990000001

```bash
curl -X 'GET' \
  'http://localhost:8002/api/v1/user-data?phone=79990000001' \
  -H 'accept: application/json'
```

### PUT api/v1/user-data

1. Cоздать новый профиль + новый кредит для пользователя 79990000006

```bash
curl -X PUT \
  'http://localhost:8002/api/v1/user-data' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "phone": "79990000006",
    "profile": {
      "age": 26,
      "monthly_income": 100000000,
      "employment_type": "full_time",
      "has_property": true
    },
    "loan_entry": {
      "loan_id": "loan_20251020_002",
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

2. Обновить только профиль пользователя 79990000006

```bash
curl -X PUT \
  'http://localhost:8002/api/v1/user-data' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "phone": "79990000006",
    "profile": {
      "age": 28,
      "monthly_income": 9500000,
      "employment_type": "full_time",
      "has_property": false
    }
  }'
```

3. Обновить только кредит пользователя 79990000006

```bash
curl -X PUT \
  'http://localhost:8002/api/v1/user-data' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "phone": "79990000006",
    "loan_entry": {
      "loan_id": "loan_20251020_002",
      "status": "closed",
      "close_date": "2025-10-21"
    }
  }'
```

4. Обновить профиль И кредит одновременно (79990000006)

```bash
curl -X PUT \
  'http://localhost:8002/api/v1/user-data' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "phone": "79990000006",
    "profile": {
      "age": 30,
      "monthly_income": 15500000,
      "employment_type": "full_time",
      "has_property": true
    },
    "loan_entry": {
      "loan_id": "loan_20251020_002",
      "status": "open",
      "close_date": null
    }
  }'
```

### GET api/v1/loans/<loan_id>/profile-snapshot

1. Получить profile-snapshot для 79990000006

```bash
curl -X 'GET' \
  'http://localhost:8002/api/v1/loans/loan_20251020_002/profile-snapshot' \
  -H 'accept: application/json'
```
