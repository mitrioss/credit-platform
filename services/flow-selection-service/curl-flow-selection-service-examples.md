# Тестовые HTTP-запросы для flow-selection-service

Этот файл содержит готовые curl-команды для ручного тестирования flow-selection-service.
Команды можно копировать и использовать при локальной разработке или при работе через kubectl port-forward.

## Как использовать

1. Запусти сервис локально или сделай port-forward:

```bash
kubectl port-forward svc/flow-selection-service-dsapronov 8080:8000
```

2. Выполняй команды ниже прямо в терминале.

3. Все запросы обращаются к:

```bash
http://localhost:8080
```

## Тестовые номера телефонов

79990000001 — существующий пользователь №1

79990000002 — существующий пользователь №2

79990000003 — существующий пользователь №3

79990000004 — новый пользователь для тестов PUT/UPDATE

## GET /api/v1/products

1. Получить список продуктов для 79990000001 (repeater)

```bash
curl -X 'POST' \
  'http://localhost:8080/api/v1/products/' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": "79990000001"
}'
```

2. Получить список продуктов для 79990000014 (pioneer)

```bash
curl -X 'POST' \
  'http://localhost:8080/api/v1/products/' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": "79990000014"
}'
```