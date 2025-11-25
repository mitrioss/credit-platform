# End2End project: Кредитный скоринг и подбор продуктов

Этот репозиторий содержит систему из четырёх микросервисов для автоматического подбора кредитных продуктов клиентам на основе их данных. Общие модели и клиенты вынесены в пакет `services/common`.

## 🧩 Архитектура

Система состоит из следующих микросервисов:

| Сервис | Описание | Порт |
|--------|---------|------|
| [`flow-selection-service`](./services/flow-selection-service/) | Определяет тип клиента (`pioneer`/`repeater`) и возвращает доступные продукты | `8000` |
| [`scoring-service`](./services/scoring-service/) | Выполняет скоринг клиентов и подбирает лучший продукт на основе правил и истории | `8001` |
| [`data-service`](./services/data-service/) | Хранит профили пользователей и историю кредитов в PostgreSQL, предоставляет API для чтения/изменения данных | `8002` |
| [`antifraud-service`](./services/antifraud-service/) | Проверяет заявки на признаки мошенничества по набору правил и возвращает решение `passed/rejected` | `8003` |
| [`common`](./services/common/) | Общие схемы, клиенты и утилиты, переиспользуемые сервисами | — |


## Требования

- Python ^3.12
- [Poetry](https://python-poetry.org/)
- Docker + Docker Compose (для Kafka и PostgreSQL)


## ⚙️ Интеграция с Kafka

Система использует **Apache Kafka** для асинхронного взаимодействия между микросервисами:

- `scoring-service` работает как **Producer** — отправляет результаты скоринга в Kafka (`topic: scoring_results`).
- `data-service` работает как **Consumer** — подписывается на этот топик и обновляет данные пользователей.

### Как это работает

#### 1️⃣ Scoring-service (Producer)

- После успешного скоринга клиенту формирует событие через `EventFactory`.
- Отправляет JSON-сообщение в топик `scoring_results` с ключом `phone`.
- Kafka гарантирует, что все события с одним `phone` будут обрабатываться **в порядке отправки**.

#### 2️⃣ Data-service (Consumer)

- Подписывается на топик `scoring_results`.
- Обрабатывает события двух типов:
  - `pioneer_accepted` → создаёт/обновляет профиль и создает первую запись истории.
  - `repeater_accepted` → добавляет новую запись в историю.
- Проверяет идемпотентность (`loan_id` не должен дублироваться).
- Коммитит offset только после успешной обработки.

---

## ⚙️ Redis

- Redis-клиент в `flow-selection-service` для кэширования кредитных продуктов; при первом запросе сервис обращается к data-service, далее данные берутся из Redis.
- `antifraud-service` использует Redis для хранения попыток проверок с TTL.

## ☸️ Развёртывание в Kubernetes

### Helm chart'ы (рекомендуется)

В каталоге `helm/` лежат готовые chart'ы для сервисов data-service, scoring-service и flow-selection-service (для antifraud-service пока не добавлен). Пример установки в namespace `test`:

```bash
helm upgrade --install data-service-dsapronov helm/data-service -n test
helm upgrade --install scoring-service-dsapronov helm/scoring-service -n test
helm upgrade --install flow-selection-service-dsapronov helm/flow-selection-service -n test
```

Что важно знать:
- теги образов и ресурсы задаются в `helm/<service>/values.yaml` (по умолчанию используется тег `9efad35e`);
- конфиги подаются через ConfigMap (`config.yaml` монтируется в контейнер и берётся из `values.data`);
- доступ к приватному реестру ожидает секрет `gitlab-regcred` в namespace `test`;
- секреты БД/Redis/Kafka берутся из `db-credentials-dsapronov` (envFrom).

### Ручные манифесты

Для data-service, scoring-service и flow-selection-service подготовлены манифесты в `services/<service>/manifest`. Каталоги содержат `ConfigMap`, `Secret`, `Deployment` и `Service`, уже подготовленные под namespace `test`, лейбл `student=dsapronov` и HTTP-пробы `/health/live`, `/health/ready`. Для antifraud-service пока нет готовых Kubernetes шаблонов в репозитории.

``` bash
kubectl config set-context --current --namespace=test
```

## Применение манифестов `<service>`

``` bash
kubectl apply -f services/<service>/manifest/configmap.yaml
kubectl apply -f services/<service>/manifest/secret.yaml         # Если есть
kubectl apply -f services/<service>/manifest/job-migrate.yaml    # Если есть
kubectl apply -f services/<service>/manifest/deployment.yaml
kubectl apply -f services/<service>/manifest/service.yaml
```

## Проверка миграций

``` bash
kubectl get jobs
kubectl logs -l job-name=<service>-migrate-dsapronov --tail=100 -f
kubectl delete job <service>-migrate-dsapronov --ignore-not-found
```

## Перезапуск `<service>`

``` bash
kubectl rollout restart deployment <service>-dsapronov
```

## Отладка pod `<service>`

``` bash
kubectl get pods -l app=<service>
kubectl describe pod <service>-dsapronov-xxxxxxxxxx-yyyyy
kubectl logs <service>-dsapronov-xxxxxxxxxx-yyyyy
```

## Port-forward

``` bash
kubectl port-forward svc/<service>-dsapronov 8080:8000
```

Для других сервисов:

data-service → обычно 8002

scoring-service → обычно 8001

flow-selection-service → обычно 8000

## Удаление Deployment `<service>`

``` bash
kubectl delete deployment <service>-dsapronov --ignore-not-found
```

> ℹ️ Детальные инструкции по окружению, локальному запуску, тестам и Kubernetes находятся в файлах `services/<service>/CONTRIBUTING.md` (см. разделы «Быстрый старт», «Kubernetes»).

## 🚀 Быстрый запуск

Kafka и PostgreSQL настроены через `docker-compose.yml` в корне проекта.
Тот же compose-файл собирает локальные образы сервисов и прогоняет миграции.

### ▶️ Запуск

```bash
docker compose up -d
```

Эта команда запустит:
- Zookeeper, Kafka и Kafka UI (http://localhost:8085) — со встроенными healthchecks и хранением данных в volume `kafka_data`.
- Redis (порт `6379`) — кэш для flow-selection-service и antifraud-service (TTL попыток).
- PostgreSQL + pgAdmin (http://localhost:5050); данные БД живут в volume `postgres_data`.
- Контейнер `migrations`, который один раз применит `alembic upgrade head` к PostgreSQL.
- Контейнеры приложений:
  - `antifraud-service` (http://localhost:8003)
  - `data-service` (http://localhost:8002)
  - `scoring-service` (http://localhost:8001)
  - `flow-selection-service` (http://localhost:8000)

### ⏹️ Остановка

```bash
docker compose down
```

Если нужно удалить все данные:

```bash
docker compose down -v
```

## 🧱 Контейнеры docker-compose

| Контейнер | Назначение | Порт |
|------------|-------------|------|
| `zookeeper` | Координатор Kafka брокеров | `2181` |
| `kafka` | Основной брокер Kafka (внешний порт `9092`, внутренний `29092`) | `9092` |
| `kafka-ui` | Веб-интерфейс для просмотра топиков, сообщений и состояния | `8085` |
| `postgres` | Основная PostgreSQL для сервисов | `5432` |
| `pgadmin` | Веб-интерфейс для администрирования PostgreSQL | `5050` |
| `redis` | Кэш кредитных продуктов в flow-selection-service | `6379` |
| `migrations` | Контейнер, прогоняющий Alembic миграции | — |
| `antifraud-service` | Проверка заявок на мошенничество (правила + кэш в Redis) | `8003` |
| `data-service` | API для профилей/займов, потребитель Kafka | `8002` |
| `scoring-service` | Продюсер Kafka для результатов скоринга | `8001` |
| `flow-selection-service` | Определяет тип клиента и возвращает продукты | `8000` |

---

## 🐳 Dockerfile'ы сервисов
- `services/data-service/Dockerfile`
- `services/antifraud-service/Dockerfile`
- `services/scoring-service/Dockerfile`
- `services/flow-selection-service/Dockerfile`

Каждый Dockerfile:
1. Собирает зависимости через Poetry в builder-слое.
2. Копирует общий пакет `services/common`.
3. Запускает соответствующий `service.py`, принимая путь к конфигу через аргументы (`CMD ["-c", ".../config/dev.yaml"]`).

Эти образы используются как локально (`docker compose up`), так и в GitLab CI (jobs `*_build` / `*_push`).

## Конфигурация

Конфигурационные файлы расположены в `services/<имя сервиса>/src/app/config/` (для `antifraud-service` — в `services/antifraud-service/src/config/`). По умолчанию используется профиль `dev.yaml`; для тестов и production подготовлены `test.yaml` и `prod.yaml`.

Сервисы, работающие с БД (`data-service`), ожидают переменную окружения `DATABASE_URL`. Для локальной PostgreSQL из docker-compose:
```bash
export DATABASE_URL="postgresql+asyncpg://shift_user:shift_password@localhost:5432/data_service"
```
Интеграционные тесты используют отдельную базу на `5433`:
```bash
export DATABASE_URL_TESTS="postgresql+asyncpg://test_user:test_password@localhost:5433/test_data_service"
```

> 💡 Когда сервисы запускаются внутри docker-compose, они используют hostnames `postgres`, `kafka`, `redis`, `data-service`. При обращении с хоста используйте `localhost` и опубликованные порты.

## 🔬 Observability (метрики и трейсинг)

- Prometheus метрики доступны по `GET /metrics` у всех сервисов; HTTP-хэндлеры автоматически считают количество запросов и длительность, добавляют `request_id` в логи.
- OpenTelemetry трейсинг: FastAPI + httpx + SQLAlchemy/Redis/Kafka; включается `monitoring.jaeger.enabled=true` в конфиге сервиса и использует OTLP endpoint (по умолчанию `http://jaeger:4318`, можно переопределить переменной `OTEL_EXPORTER_OTLP_ENDPOINT`).
- Логи настраиваются через `monitoring.logging` в `services/<service>/src/app/config/*.yaml` и подключаются при старте сервиса через `common.core.logging.setup_logging`.
- Сервисные README/CONTRIBUTING содержат локальные команды (`/health`, переменные окружения, helm values) — см. `services/<service>/CONTRIBUTING.md`.

---

## 🧪 Тестирование

Каждый сервис содержит юнит- и интеграционные тесты в `services/<имя>/src/tests/`.

---

## 📚 Дополнительные материалы

- Документация, примеры запросов и данные для тестирования описаны в README каждого сервиса.
- Пошаговые инструкции по локальному запуску, тестам и проверкам собраны в `services/<имя сервиса>/CONTRIBUTING.md`.
- Готовые curl-примеры для тестирования сервисов находятся в:
  - services/data-service/curl-data-service-examples.md
  - services/scoring-service/curl-scoring-service-examples.md
  - services/flow-selection-service/curl-flow-selection-service-examples.md
  - services/antifraud-service/curl-antifraud-service-examples.md
