# Тестовые HTTP-запросы для scoring-service

Этот файл содержит готовые curl-команды для ручного тестирования scoring-service.
Команды можно копировать и использовать при локальной разработке или при работе через kubectl port-forward.

## Как использовать

1. Запусти сервис локально или сделай port-forward:

```bash
kubectl port-forward svc/scoring-service-dsapronov 8081:8001
```

2. Выполняй команды ниже прямо в терминале.

3. Все запросы обращаются к:

```bash
http://localhost:8081
```

## Тестовые номера телефонов

79990000001 — существующий пользователь №1

79990000002 — существующий пользователь №2

79990000003 — существующий пользователь №3

79990000004 — новый пользователь для тестов PUT/UPDATE

## POST /api/v1/scoring/pioneer

1. Скоринг pioneer'a с accepted

```bash
curl -X 'POST' \
  'http://localhost:8081/api/v1/scoring/pioneer' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "phone": "79990000005",
    "age": 26,
    "monthly_income": 100000,
    "employment_type": "full_time",
    "has_property": true
  },
  "products": [
    {
      "name": "MicroLoan",
      "max_amount": 500000,
      "term_days": 365,
      "interest_rate_daily": 0.5
    }
  ]
}'
```

2. Скоринг pioneer'a с rejected

```bash
curl -X 'POST' \
  'http://localhost:8081/api/v1/scoring/pioneer' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "phone": "79990000025",
    "age": 18,
    "monthly_income": 10000,
    "employment_type": "freelance",
    "has_property": false
  },
  "products": [
    {
      "name": "MicroLoan",
      "max_amount": 500000,
      "term_days": 365,
      "interest_rate_daily": 0.5
    }
  ]
}'
```

## POST /api/v1/scoring/repeater

1. Скоринг repeater'a с accepted

```bash
curl -X 'POST' \
  'http://localhost:8081/api/v1/scoring/repeater' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": "79990000002",
  "products": [
    {
      "name": "AdvantagePlus",
      "max_amount": 500000,
      "term_days": 365,
      "interest_rate_daily": 0.5
    }
  ]
}'
```

2. Скоринг repeater'a с rejected

```bash
curl -X 'POST' \
  'http://localhost:8081/api/v1/scoring/repeater' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": "79990000001",
  "products": [
    {
      "name": "LoyaltyLoan",
      "max_amount": 500000,
      "term_days": 365,
      "interest_rate_daily": 0.5
    }
  ]
}'
```