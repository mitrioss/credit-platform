# End2End project: Кредитный скоринг и подбор продуктов

Этот репозиторий содержит систему из трёх микросервисов для автоматического подбора кредитных продуктов клиентам на основе их данных. Общие модели и клиенты вынесены в пакет `services/common`.


## 🧩 Архитектура

Система состоит из следующих микросервисов:

| Сервис | Описание | Порт |
|--------|---------|------|
| [`flow-selection-service`](./services/flow-selection-service/) | Определяет тип клиента (`pioneer`/`repeater`) и возвращает доступные продукты | `8000` |
| [`scoring-service`](./services/scoring-service/) | Выполняет скоринг клиентов и подбирает лучший продукт на основе правил и истории | `8001` |
| [`data-service`](./services/data-service/) | Хранит профили пользователей и историю кредитов в PostgreSQL, предоставляет API для чтения/изменения данных | `8002` |
| [`common`](./services/common/) | Общие схемы, клиенты и утилиты, переиспользуемые сервисами | — |


## Требования
- Python ^3.12
- [Poetry](https://python-poetry.org/)
- Docker + Docker Compose (для Kafka и PostgreSQL)


## ⚙️ Интеграция с Kafka

Система использует **Apache Kafka** для асинхронного взаимодействия между микросервисами:

- `scoring-service` работает как **Producer** — отправляет результаты скоринга в Kafka (`topic: scoring_results`).
- `data-service` работает как **Consumer** — подписывается на этот топик и обновляет данные пользователей.

## ⚙️ Redis

- Добавлен Redis-клиент в `flow-selection-service` для кэширования кредитных продуктов; при первом запросе сервис обращается к data-service, далее данные берутся из Redis.

## 🚀 Как запустить

Kafka и PostgreSQL настроены через `docker-compose.yml` в корне проекта.
Тот же compose-файл собирает локальные образы сервисов и прогоняет миграции.

### ▶️ Запуск

```bash
docker compose up -d
```

Эта команда запустит:
- Zookeeper, Kafka и Kafka UI (http://localhost:8085) — со встроенными healthchecks и хранением данных в volume `kafka_data`.
- Redis (порт `6379`) — кэш для flow-selection-service.
- PostgreSQL + pgAdmin (http://localhost:5050); данные БД живут в volume `postgres_data`.
- Контейнер `migrations`, который один раз применит `alembic upgrade head` к PostgreSQL.
- Контейнеры приложений:
  - `data-service` (http://localhost:8002)
  - `scoring-service` (http://localhost:8001)
  - `flow-selection-service` (http://localhost:8000)

### ⏹️ Остановка

```bash
docker compose down
```

Если нужно удалить все данные Kafka (все топики и сообщения):

```bash
docker compose down -v
```

---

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
| `data-service` | API для профилей/займов, потребитель Kafka | `8002` |
| `scoring-service` | Продюсер Kafka для результатов скоринга | `8001` |
| `flow-selection-service` | Определяет тип клиента и возвращает продукты | `8000` |

---


## 🧠 Как это работает

### 1️⃣ Scoring-service (Producer)
- После успешного скоринга клиенту формирует событие через `EventFactory`.
- Отправляет JSON-сообщение в топик `scoring_results` с ключом `phone`.
- Kafka гарантирует, что все события с одним `phone` будут обрабатываться **в порядке отправки**.

### 2️⃣ Data-service (Consumer)
- Подписывается на топик `scoring_results`.
- Обрабатывает события двух типов:
  - `pioneer_accepted` → создаёт/обновляет профиль и создает первую запись истории.
  - `repeater_accepted` → добавляет новую запись в историю.
- Проверяет идемпотентность (`loan_id` не должен дублироваться).
- Коммитит offset только после успешной обработки.

---

## Конфигурация

Конфигурационные файлы расположены в `services/<имя сервиса>/src/app/config/`. По умолчанию используется профиль `dev.yaml`; для тестов и production подготовлены `test.yaml` и `prod.yaml`.

Сервисы, работающие с БД (`data-service`), ожидают переменную окружения `DATABASE_URL`. Для локальной PostgreSQL из docker-compose:
```bash
export DATABASE_URL="postgresql+asyncpg://shift_user:shift_password@localhost:5432/data_service"
```
Интеграционные тесты используют отдельную базу на `5433`:
```bash
export DATABASE_URL_TESTS="postgresql+asyncpg://test_user:test_password@localhost:5433/test_data_service"
```

> 💡 Когда сервисы запускаются внутри docker-compose, они используют hostnames `postgres`, `kafka`, `redis`, `data-service`. При обращении с хоста используйте `localhost` и опубликованные порты.

## 🐳 Dockerfile'ы сервисов
- `services/data-service/Dockerfile`
- `services/scoring-service/Dockerfile`
- `services/flow-selection-service/Dockerfile`

Каждый Dockerfile:
1. Собирает зависимости через Poetry в builder-слое.
2. Копирует общий пакет `services/common`.
3. Запускает соответствующий `service.py`, принимая путь к конфигу через аргументы (`CMD ["-c", ".../config/dev.yaml"]`).

Эти образы используются как локально (`docker compose up`), так и в GitLab CI (jobs `*_build` / `*_push`).

## 🧪 Тестирование

Каждый сервис содержит юнит- и интеграционные тесты в `services/<имя>/src/tests/`.

## 📚 Дополнительные материалы

- Документация, примеры запросов и данные для тестирования описаны в README каждого сервиса.
- Пошаговые инструкции по локальному запуску, тестам и проверкам собраны в `services/<имя сервиса>/CONTRIBUTING.md`.
