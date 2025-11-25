# Тестовые HTTP-запросы для antifraud-service

Этот файл содержит готовые curl-команды для ручного тестирования antifraud-service.
Команды можно копировать и использовать при локальной разработке или при работе через kubectl port-forward.

## Как использовать

1. Запусти сервис.

2. Выполняй команды в Swagger.

3. Выполняй команды ниже прямо в терминале.

4. Все запросы обращаются к:

```bash
http://localhost:8003
```

## Тестовые данные

79990000001 — существующий пользователь №1, который проходит antifraud и scoring

79990000002 — существующий пользователь №2, который проходит antifraud и не проходит scoring

79990000003 — существующий пользователь №3, который не проходит antifraud по B1-B3

79990000004 — существующий пользователь №4, который не проходит antifraud по R1-R3

## Json для Swagger

### POST /api/v1/antifraud/pioneer/check

1. Pioneer decision - passed

```json
{
  "user_data": {
    "age": 32,
    "employment_type": "full_time",
    "has_property": true,
    "monthly_income": 1500000,
    "phone": "79990000010"
  }
}
```

2. Pioneer decision - rejected B1-B3

```json
{
  "user_data": {
    "age": 17,
    "employment_type": "unemployed",
    "has_property": false,
    "monthly_income": 1500,
    "phone": "79990000011"
  }
}
```

3. Pioneer decision - rejected P2 (P1 сделайте больше запросов)

```json
{
  "user_data": {
    "age": 18,
    "employment_type": "full_time",
    "has_property": true,
    "monthly_income": 10000,
    "phone": "79990000012"
  }
}
```

### POST /api/v1/antifraud/repeater/check

1. Repeater decision - passed

```json
{
  "phone": "79990000001",
  "current_profile": {
    "age": 26,
    "employment_type": "full_time",
    "has_property": false,
    "monthly_income": 50000
  }
}
```

2. Repeater decision - rejected B1-B3

```json
{
  "phone": "79990000003",
  "current_profile": {
    "age": 17,
    "employment_type": "unemployed",
    "has_property": false,
    "monthly_income": 9999
  }
}
```

3. Repeater decision - rejected P1-P3 (monthly_income=30000)

```json
{
  "phone": "79990000004",
  "current_profile": {
    "age": 27,
    "employment_type": "freelance",
    "has_property": true,
    "monthly_income": 15000
  }
}
```

## Curl

### POST /api/v1/antifraud/pioneer/check

1. Pioneer decision - passed

```bash
curl -X 'POST' \
  'http://localhost:8003/api/v1/antifraud/pioneer/check' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "age": 32,
    "employment_type": "full_time",
    "has_property": true,
    "monthly_income": 1500000,
    "phone": "79990001011"
  }
}'
```

2. Pioneer decision - rejected B1-B3

```bash
curl -X 'POST' \
  'http://localhost:8003/api/v1/antifraud/pioneer/check' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "age": 17,
    "employment_type": "unemployed",
    "has_property": false,
    "monthly_income": 1500,
    "phone": "79990000011"
  }
}'
```

3. Pioneer decision - rejected P1-P2

```bash
curl -X 'POST' \
  'http://localhost:8003/api/v1/antifraud/pioneer/check' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "age": 18,
    "employment_type": "full_time",
    "has_property": true,
    "monthly_income": 10000,
    "phone": "79990000012"
  }
}'
```

### POST /api/v1/antifraud/repeater/check

1. Repeater decision - passed

```bash
curl -X 'POST' \
  'http://localhost:8003/api/v1/antifraud/repeater/check' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": "79990000001",
  "current_profile": {
    "age": 26,
    "employment_type": "full_time",
    "has_property": false,
    "monthly_income": 50000
  }
}'
```

2. Repeater decision - rejected B1-B3

```bash
curl -X 'POST' \
  'http://localhost:8003/api/v1/antifraud/repeater/check' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": "79990000003",
  "current_profile": {
    "age": 17,
    "employment_type": "unemployed",
    "has_property": false,
    "monthly_income": 9999
  }
}
```

3. Repeater decision - rejected P1-P3 (monthly_income=30000)

```bash
curl -X 'POST' \
  'http://localhost:8003/api/v1/antifraud/repeater/check' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": "79990000004",
  "current_profile": {
    "age": 27,
    "employment_type": "freelance",
    "has_property": true,
    "monthly_income": 15000
  }
}'
```
