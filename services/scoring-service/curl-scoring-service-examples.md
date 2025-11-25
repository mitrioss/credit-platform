# Тестовые HTTP-запросы для scoring-service

Этот файл содержит готовые curl-команды для ручного тестирования scoring-service.
Команды можно копировать и использовать при локальной разработке или при работе через kubectl port-forward.

## Как использовать

1. Запусти сервис локально или сделай port-forward:

```bash
kubectl port-forward svc/scoring-service-dsapronov 8001:8001
```

2. Выполняй команды ниже прямо в терминале.

2. Выполняй команды в Swagger.

4. Все запросы обращаются к:

```bash
http://localhost:8001
```

## Тестовые данные

79990000001 — существующий пользователь №1, который проходит antifraud и scoring

79990000002 — существующий пользователь №2, который проходит antifraud и не проходит scoring

79990000003 — существующий пользователь №3, который не проходит antifraud по B1-B3

79990000004 — существующий пользователь №4, который не проходит antifraud по R1-R3

## Json для Swagger

### POST /api/v1/scoring/pioneer

1. Скоринг pioneer'a с accepted

```json
{
  "user_data": {
    "phone": "79990000010",
    "age": 32,
    "monthly_income": 1500000,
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
}
```

2. Скоринг pioneer'a с rejected

```json
{
  "user_data": {
    "phone": "79990000011",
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
}
```

3. Скоринг pioneer'a с rejected antifraud

```json
{
  "user_data": {
    "phone": "79990000012",
    "age": 18,
    "monthly_income": 10000,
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
}
```

### POST /api/v1/scoring/repeater

1. Скоринг repeater'a с accepted

```json
{
  "phone": "79990000001",
  "products": [
    {
      "name": "LoyaltyLoan",
      "max_amount": 500000,
      "term_days": 365,
      "interest_rate_daily": 0.5
    }
  ]
}
```

2. Скоринг repeater'a с rejected

```json
{
  "phone": "79990000002",
  "products": [
    {
      "name": "LoyaltyLoan",
      "max_amount": 500000,
      "term_days": 365,
      "interest_rate_daily": 0.5
    }
  ]
}
```

3. Скоринг repeater'a с rejected antifraud

```json
{
  "phone": "79990000003",
  "products": [
    {
      "name": "LoyaltyLoan",
      "max_amount": 500000,
      "term_days": 365,
      "interest_rate_daily": 0.5
    }
  ]
}
```

## Curl

### POST /api/v1/scoring/pioneer

1. Скоринг pioneer'a с accepted

```bash
curl -X 'POST' \
  'http://localhost:8001/api/v1/scoring/pioneer' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "phone": "79990000010",
    "age": 32,
    "monthly_income": 1500000,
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
  'http://localhost:8001/api/v1/scoring/pioneer' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "phone": "79990000011",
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

3. Скоринг pioneer'a с rejected antifraud

```bash
curl -X 'POST' \
  'http://localhost:8001/api/v1/scoring/pioneer' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "phone": "79990000012",
    "age": 18,
    "monthly_income": 10000,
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

### POST /api/v1/scoring/repeater

1. Скоринг repeater'a с accepted

```bash
curl -X 'POST' \
  'http://localhost:8001/api/v1/scoring/repeater' \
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

2. Скоринг repeater'a с rejected

```bash
curl -X 'POST' \
  'http://localhost:8001/api/v1/scoring/repeater' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": "79990000002",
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

3. Скоринг repeater'a с rejected antifraud

```bash
curl -X 'POST' \
  'http://localhost:8001/api/v1/scoring/repeater' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": "79990000003",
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