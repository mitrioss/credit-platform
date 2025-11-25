# Список изменений

## Общие изменения

### 23.11.2025

#### Изменено
- Корневой README: добавлен **antifraud-service**

### 20.11.2025

#### Добавлено
- Общий модуль наблюдаемости: Prometheus-метрики (`common.core.metrics`), OpenTelemetry-трейсинг (`common.core.tracing`), настройка логов через `common.core.logging` и middleware `common.middleware.metrics` с `request_id`.
- В `pyproject.toml` добавлены зависимости `prometheus-client`, весь стек `opentelemetry-*` и `sentry-sdk` для трейсинга и сбора метрик.

#### Изменено
- Старый `common/system/middleware.py` заменён новой структурой `common/core` + `common/middleware`; клиенты и консьюмеры используют стандартный `logging`.

### 07.11.2025

#### Добавлено
- В репозиторий добавлен `.dockerignore`, исключающий кеши, тестовые артефакты и документацию из контекста сборки Docker/CI.
- Подготовлены единые multi-stage Dockerfile'ы для `data-service`, `flow-selection-service` и `scoring-service`, которые устанавливают зависимости через Poetry и используются в compose и CI.
- В `docker-compose` добавлены сервисы `migrations`, `data-service`, `scoring-service` и `flow-selection-service`, собираемые из локального репозитория; для Postgres и Kafka настроены именованные volume'ы.

#### Изменено
- Стек окружения в `docker-compose` получил имена контейнеров, политики `restart: unless-stopped`, healthcheck'и Kafka/Postgres и замену `postgres_test` на миграционный контейнер; Redis перенесён в общий INFRA-блок.
- GitLab CI расширен стадиями `build` и `push`, шаблонами `.docker_build_base`/`.docker_push_base` и jobs на сборку/публикацию образов всех сервисов; data-service тесты ускорены за счёт тихой установки зависимостей.
- Управление зависимостями: `httpx` перенесён в runtime-зависимости, а `pytest-asyncio` и `pytest-mock` вынесены в dev-группу Poetry.

### 01.11.2025

#### Добавлено
- В docker-compose добавлен сервис Redis (`redis:7-alpine`) и команда для ограничения памяти.
- В монорепозиторий добавлена зависимость `redis` для асинхронного клиента.

---

### 28.10.2025

#### Добавлено
- В docker-compose добавлен сервис `postgres_test` для запуска отдельной тестовой БД PostgreSQL (порт `5433`).

--- 

### 24.10.2025

--- 

#### Изменено
- Корневой README дополнен. Добавлено описание Kafka и обновлён процесс локального запуска (через `docker compose up -d`).

--- 

### 22.10.2025

#### Добавлено

- В common добавлен `base_conifg` - универсальный загрузчик который реализуется в каждом микросервисе.
- Добавлен логгер.

--- 

## Antifraud Service

### 22.11.2025

#### Добавлено
- Реализован микросервис **Antifraud Service** для проверки клиентов (новых и повторных) на фрод.
- Eндпоинты:
  - `POST /api/v1/pioneer/check` — проверка новых клиентов на основе данных профиля и количества заявок за n часов.
  - `POST /api/v1/repeater/check` — проверка повторных клиентов на основе текущего профиля и кредитной истории.
- Правила проверок через YAML-конфиги:
  - `common.yaml` — возраст, доход, тип занятости (общие для всех).
  - `pioneer.yaml` — максимум попыток за n часов, минимум дохода при наличии недвижимости.
  - `repeater.yaml` — пороги дохода, дни профиля и риски занятости.
- Протокол `RepositoryProtocol` для абстракции доступа к истории и профилю пользователя.
- Сервис `AntifraudService` с методами `pioneer_check` и `repeater_check`.
- Эндпоинты обрабатывают ошибки `UserNotFoundError`, `DataServiceUnavailableError`, `ValidationError`.
- Unit- и интеграционные тесты для всех проверок и ошибок.
- Примеры запросов в `curl-antifraud-service-examples.md`.

---

## Data Service

### 23.11.2025

- Добавлена таблица `profile_snapshots` для хранения профиля пользователя на момент взятия кредита

- Реализована логика создания и получения `profile_snapshots`

- Реализован эндпоинт для получния `profile_snapshots`

#### Изменено
- README сервиса: добавлено описание использования antifraud-service.

- Обновлены примеры запросов в `curl-data-service-examples.md`

### 20.11.2025

#### Добавлено
- OpenTelemetry-трейсинг: инструментация FastAPI/Kafka/SQLAlchemy и спаны в методах `DataService` с доп атрибутами.
- Эндпоинт `/metrics` отдающий метрики Prometheus.
- Prometheus-метрики: инициализация `init_service_metrics`, middleware для подсчёта HTTP-запросов/длительности с `request_id`, отдельный роут `/metrics`.

#### Изменено
- Конфиги (`dev/prod/test.yaml`) дополнены секцией `monitoring` (prometheus/jaeger/logging); сервис грузит настройки логирования через `setup_logging`.
- Lifespan поднимает трейсинг и метрики до создания репозиториев/консьюмера, автоматически инструктирует SQLAlchemy и завершает метрики при остановке.

### 16.11.2025

#### Добавлено
- Helm chart `helm/data-service`: шаблоны Deployment/Service/ConfigMap c лейблом `student=dsapronov`, imagePullSecret `gitlab-regcred`, монтированием `config.yaml` из ConfigMap и поддержкой переменной `CONFIG_FILE`/секретов с БД.
- `values.yaml` с образом в GitLab Registry (тег `9efad35e`), ресурсными лимитами, HTTP-пробами `/health/live`, `/health/ready` и адресами PostgreSQL/Kafka для окружения `test`.

### 12.11.2025

#### Добавлено
- Появился каталог `services/data-service/manifest` с Deployment/Service/ConfigMap/Secret для namespace `test`, лейблами `student=dsapronov` и готовыми HTTP-пробами `/health/live`, `/health/ready`.
- В API появился `/health`-роутер: `live` проверяет только процесс, а `ready` параллельно валидирует подключение к PostgreSQL и Kafka через `TaskGroup`.
- `PostgresRepository` получил метод `check_connection`, который выполняет `SELECT 1` для health-check'ов.
- Лайфспан FastAPI теперь сохраняет экземпляр `ScoringServiceConsumer` в `request.state`, чтобы readiness-маршрут мог проверять Kafka.
- Добавлен `curl-data-service-examples.md` с примерами запросов для сервиса
#### Изменено
- `KafkaConsumer.is_connected` использует `_client.fetch_all_metadata()`, чтобы корректно отлавливать недоступность брокера.
- В `routers/depends.py` добавлен get_consumer для `routers/health.py`

### 07.11.2025

#### Изменено
- Dev-конфигурация слушает `0.0.0.0`, чтобы сервис работал внутри контейнера, и подключается к Kafka по `kafka:29092`.
- Prod-конфигурация переключена на хранилище PostgreSQL и тот же Kafka-брокер `kafka:29092`.

### 31.10.2025

#### Добавлено
- HTTP-эндпоинт `GET /api/v1/products` с поддержкой фильтрации по типу флоу (`pioneer`/`repeater`).
- Сервис и репозиторий продуктов (`ProductService`, `ProductRepository`), ORM-модель `Product` и Alembic-миграция `330c0faceaed_add_products_table`, создающая таблицу `products`.
- Функция `populate_products`, автоматически наполняющая таблицу дефолтным каталогом в debug-режиме и интеграционных тестах.
- Новые unit- и интеграционные тесты для каталога продуктов (`test_product_service.py`, `test_get_products.py`).

#### Изменено
- Жизненный цикл приложения создаёт и прокидывает `ProductService` через `request.state` и `dependency_overrides`.
- `populate_repository` дополнен справочными значениями продуктов и использует общее заполнение таблиц.

--- 

### 28.10.2025

#### Изменено
- Приложение теперь всегда инициализирует `PostgresRepository` через `create_engine_and_session`; наполнение тестовыми данными выполняется только в отладочном режиме.
- `DataService` проверяет существование займа перед обновлением и возвращает `404`, если `loan_id` не найден. Добавлена идемпотентность: повторное создание займа с тем же `loan_id` пропускает запись без ошибки.
- HTTP-роутер обрабатывает `InvalidUserDataError`, возвращая клиенту корректный статус.
- Kafka consumer больше не ожидает `DataConflictError`, опираясь на идемпотентность сервиса.

#### Добавлено
- Интеграционные тесты используют реальную PostgreSQL через новый фикстурный набор (`tests/integration/conftest.py`); для тестов создаётся отдельный engine и чистая схема.

#### Удалено
- In-memory репозиторий `DataRepository` и связанные unit-тесты.

--- 

### 27.10.2025

#### Добавлено
- **Интеграция PostgreSQL в data-service**:
  - Настроено подключение к PostgreSQL.
  - Добавлены асинхронные модели SQLAlchemy (`AsyncAttrs`, `DeclarativeBase`).
- **Созданы ORM-модели:**
  - `Profile` — профиль пользователя (номер телефона, доход, возраст, тип занятости, наличие недвижимости).
  - `LoanEntry` — кредитная запись, связанная с пользователем.
- **Реализованы связи:**
  - Один `Profile` ↔ Много `LoanEntry` (One-to-Many).
  - Настроено каскадное удаление `ondelete="CASCADE"`.
- **Подключён Alembic**:
  - Инициализирована структура `src/app/data_sources/alembic/`.
  - Настроен `env.py` для асинхронного движка и метаданных моделей.
  - Добавлен `alembic.ini`.
  - Настроено подключение через yaml файл в env.py.
  - Сгенерирована и применена первая миграция — создание таблиц `profiles` и `loan_entries`.
- **Добавлен README для Alembic**:
  - Описаны команды для генерации и применения миграций.

#### Изменено
- Обновлена структура проекта `data-service`:
  - Добавлена новая директория `models/` в `data_sources/`.
- Конфигурация проекта обновлена для поддержки PostgreSQL и Alembic.

---

### 24.10.2025

#### Добавлено
- Интеграция с **Kafka**:
  - Добавлен асинхронный consumer `ScoringServiceConsumer` (наследник `KafkaConsumer`).
  - Подписка на топик `scoring_results`.
  - Автоматический запуск и остановка consumer'а при старте и завершении FastAPI (lifespan).
- Поддержка событий из `scoring-service`:
  - `pioneer_accepted` — создание профиля и первой записи истории.
  - `repeater_accepted` — добавление новой записи истории.
- Добавлена **идемпотентность** при добавлении кредитных записей:
  - Проверка `loan_id` перед добавлением в историю.
  - При дубликате — сообщение игнорируется, offset коммитится.
- Добавлен **корректный коммит offset** только после успешной обработки сообщения.
  - При ошибках — сообщение не коммитится и повторно обрабатывается при рестарте.
- Обновлена структура `service.py`:
  - Запуск `KafkaConsumer` теперь через lifespan-контекст менеджер.
- Добавлены логи:
  - Подробные сообщения об успешной/неудачной обработке и коммите offset.
  - Логирование ошибок при JSONDecodeError и KafkaConnectionError.
- Конфигурация `KafkaConfig`

#### Изменено
- README полностью обновлён:
  - Добавлено описание Kafka Consumer.
  - Добавлены примеры Kafka сообщений.
  - Описана логика идемпотентности и коммитов.
- Unit- и integration-тесты дополнены сценариями Kafka (с mock’ом AIOKafkaConsumer).

--- 

### 22.10.2025

#### Изменено

- Функция `_create_or_update_loan_entry` сервиса `data_service` дублировала логику обновления данных из репозитория и была упрощена.

--- 

### 19.10.2025

#### Добавлено
- Микросервис **Data Service** для работы с профилями пользователей и кредитными продуктами.
- Pydantic-схемы:
  - `Profile` с валидацией:
    - `age` > 0 и < 120,
    - `monthly_income` > 0,
    - `employment_type` из `EmploymentType`,
    - наличие недвижимости (`has_property`).
  - `LoanEntry` с валидацией:
    - `amount` > 0,
    - `term_days` > 0,
    - `status` и `close_date` согласованы (`close_date = null` только если `status = "open"`),
    - даты в формате `YYYY-MM-DD`.
- Эндпоинты:
  - `PUT /api/v1/user-data` — создание/обновление профиля и кредитного продукта.
  - `GET /api/v1/user-data` — получение информации по номеру телефона.
- Исключения для бизнес-логики:
  - `DataNotFoundError`, `DataConflictError`.
- Полный набор unit- и интеграционных тестов для всех сценариев:
  - создание и обновление профиля,
  - создание и обновление кредитного продукта,
  - ошибки при отсутствии пользователя,
  - конфликты при повторной записи,
  - валидация телефонного номера,
  - проверка логики `close_date` и статусов займов.

--- 

## Scoring Service

### 23.11.2025

- Добавлена логика обращения к antifraud-service

#### Изменено
- README сервиса: описание скоринга обновлено с учётом обязательной проверки через antifraud-service.

---

### 20.11.2025

#### Добавлено
- OpenTelemetry-инструментация FastAPI/httpx/Kafka и трейсинг в методах `ScoringService` c доп атрибутами и событием отправки в Kafka.
- Эндпоинт отдающий метрики Prometheus.
- Prometheus-метрики: middleware для учёта HTTP-запросов и роут `/metrics`.

#### Изменено
- Конфиги (`dev/prod/test.yaml`) дополнились секцией `monitoring` (prometheus/jaeger/logging); сервис настраивает логирование через `setup_logging` и инициализирует трейсинг/метрики перед созданием продюсера и клиента Data Service.
- Lifespan корректно останавливает Kafka-продюсер и обновляет метрики при завершении работы.

### 16.11.2025

#### Добавлено
- Helm chart `helm/scoring-service` с шаблонами Deployment/Service/ConfigMap, лейблом `student=dsapronov`, imagePullSecret `gitlab-regcred`, монтированием `config.yaml` и HTTP-пробами `/health/live`, `/health/ready`; `values.yaml` содержит образ `9efad35e`, ресурсы и настройки Kafka/Data Service.
- Пример деплоймента (`dep.yaml`) для namespace `test` с одной репликой, пробами и volume из ConfigMap.

### 13.11.2025

#### Добавлено
- Добавлен `/health`-роутер: liveness возвращает 200 OK, а readiness через `TaskGroup` одновременно дергает `data-service /health/live` и проверяет подключение Kafka-продюсера; при любой ошибке отдаётся 503.
- Создан каталог `services/scoring-service/manifest` (Deployment/Service/ConfigMap) для namespace `test` c лейблами `student=dsapronov` и HTTP-пробами `/health/live`, `/health/ready`.
- Добавлен `curl-scoring-service-examples.md` с примерами запросов для сервиса

### 07.11.2025

#### Изменено
- Dev-конфигурация слушает `0.0.0.0`, обращается к data-service по `http://0.0.0.0:8002` и использует Kafka-хост `kafka:29092`.
- Prod-конфигурация Kafka обновлена на `kafka:29092`, чтобы совпадать с docker-compose стеком.

### 24.10.2025

#### Добавлено
- В `ScoringService` добавлена логика отправки сообщений в Kafka при успешном одобрении.
- Интеграция с **Kafka**:
  - Реализован `KafkaProducer` на базе `AIOKafkaProducer`.
  - Отправка событий в топик `scoring_results` после успешного скоринга.
  - События создаются через `EventFactory`.
- Добавлены новые типы событий:
  - `pioneer_accepted`
  - `repeater_accepted`
- Добавлены поля:
  - `version` (версия схемы сообщения)
  - `occurred_at` (время в ISO 8601, UTC)
  - `loan_id` (уникальный идентификатор `loan_{phone}_{timestamp}`)
- Добавлена конфигурация Kafka (`KafkaConfig`) и её загрузка через YAML.
- Добавлены логи отправки сообщений (успех, ошибка, повторная попытка).

#### Изменено
- README дополнен разделом **Kafka-интеграции**:
  - Пояснение ролей продюсера и топика.
  - Примеры JSON сообщений.
- Обновлены тесты

---

### 21.10.2025

#### Добавлено
- Раздел "Структура проекта" и секция с конкретными примерами тестовых данных.

#### Исправлено (code review)
- Репозиторий теперь заполняется тестовыми данными для локальной проверки (см. `populate_repository`).
- Логика скоринга разделена на классы `PioneerScoringService` и `RepeaterScoringService` для лучшей инкапсуляции поведения по типу клиента.
- Оценка кредитной истории вынесена в `LoanHistoryEvaluator` (изменилась логика поиска самой старой/новой записи — больше не полагаемся на порядок элементов).
- Выбор продукта больше не полагается на жёсткий порядок.
- Добавлены и обновлены тесты (добавлен тест на 404 и обновлены тесты бизнес логики).

- Примечание: 
  - протокол `UserRepositoryProtocol` оставлен без изменений. 
  - Для каждого микросервиса 

--- 

### 14.10.2025

#### Добавлено
- Протокол `UserRepositoryProtocol` для абстракции работы с источниками данных.
- Сервис `ProductService` основной сервисный слой, инкапсулирующий бизнес-логику скоринга.
  - Отвечает за взаимодействие между правилами скоринга (scoring.py), хранилищем пользователей (UserRepository) и API-уровнем.
- Эндпоинт `POST /api/v1/scoring/repeater`, принимающий номер телефона пользователя и список кредитных продуктов.
- Модель LoanRecord — структура для хранения информации о выданных кредитах
- Добавлены новые тесты
- Общие схемы (`PhoneStr`) вынесены в `common/schemas/` и используются flow selection и scoring сервисами.

--- 

### 05.10.2025

#### Добавлено
- Реализован микросервис **Scoring Service** для скоринга новых клиентов (`pioneer`).
- Эндпоинт `POST /api/v1/scoring/pioneer`, принимающий данные пользователя и список кредитных продуктов.
- Правила скоринга на основе:
  - возраста,
  - дохода (в рублях → конвертируется в копейки),
  - типа занятости (`freelance`, `full_time`, `unemployed`),
  - наличия недвижимости.
- Логика выбора продукта по сумме баллов:
  - 5–6 → `MicroLoan`,
  - 7–8 → `QuickMoney`,
  - 9+ → `ConsumerLoan`.
- Локальное хранилище пользователей (в памяти): профиль сохраняется **только при одобрении**.
- Pydantic-схемы: `User`, `UserRequest`, `DecisionResponse`, `DecisionType`.
- Unit- и интеграционные тесты для скоринговой логики и API.
- Валидация входных данных: возврат `422` при нарушении схемы (например, неверный формат телефона).
- Интеграция в общий CI/CD pipeline репозитория.

#### Изменено
- Общая структура монорепозитория адаптирована под несколько независимых сервисов:
  - `services/scoring-service/`
  - `services/flow-selection-service/`
- Общие схемы (`Product`) вынесены в `common/schemas/` и используются flow selection и scoring сервисами.

---

## Flow Selection Service

### 20.11.2025

#### Добавлено
- OpenTelemetry-инструментация FastAPI/httpx/Redis и трейсинг в `ProductService.get_products` с доп атрибутами.
- Prometheus-метрики: middleware для учёта HTTP-запросов/длительности и роут `/metrics`.
- Эндпоинт отдающий метрики Prometheus.

#### Изменено
- Конфиги (`dev/prod/test.yaml`) расширены блоком `monitoring` (prometheus/jaeger/logging); сервис инициализирует логирование через `setup_logging` и Observability перед созданием клиентов Redis/Data Service.
- Lifespan закрывает Redis и метрики при остановке сервиса.

### 16.11.2025

#### Добавлено
- Helm chart `helm/flow-selection-service`: Deployment/Service/ConfigMap с лейблом `student=dsapronov`, imagePullSecret `gitlab-regcred`, volume с `config.yaml` и переменной `CONFIG_FILE`.
- `values.yaml` с образом из GitLab Registry (тег `9efad35e`), лимитами ресурса, HTTP-пробами `/health/live` и `/health/ready`, настройками Redis (TTL/префикс `dsapronov`) и адресами зависимостей Data Service/Kafka.

### 10.11.2025

#### Добавлено
- Конфигурации (`dev/prod/test.yaml`, ConfigMap) расширены параметром `redis.prefix`, а `RedisClient` научился добавлять префикс к каждому ключу — это позволяет делить один Redis между студентами.
- Добавлен `/health`-роутер: liveness проверяет только процесс, readiness обращается к `data-service /health/live` и отвечает 503 при ошибке.
- Добавлен `curl-flow-selection-service-examples.md` с примерами запросов для сервиса

### 07.11.2025

#### Добавлено
- В prod-конфигурации описан блок Redis (host/port/TTL), чтобы повторить dev-настройки.

#### Изменено
- Dev-конфигурация слушает `0.0.0.0`, ходит в data-service по `http://data-service:8002` и Redis в docker-compose по имени `redis`.


### 01.11.2025

#### Добавлено
- Redis-клиент (`RedisClient`) и протокол `CacheProtocol` для кэширования кредитных продуктов.
- Unit- и интеграционные тесты, покрывающие кэширование Redis и выборку продуктов.

#### Изменено
- `ProductService` теперь получает продукты через DataService и кэширует их в Redis; репозиторий и HTTP-клиент поддерживают `GET /api/v1/products`.
- Конфигурация сервиса дополнена параметрами Redis (`dev.yaml`, `test.yaml`) и инициализацией подключения в lifespan.

#### Удалено
- Локальный репозиторий дефолтных продуктов (`default_products`).

---

### 24.10.2025

#### Добавлено
- Докстринги для роутеров, схем, клиента к Data Service, сервиса и тестовых фикстур.
- Пример ответа и уточнённое описание поведения `pioneer`/`repeater` в README.

--- 

### 23.10.2025

#### Добавлено
- Добавлен DataServiceRepository для работы с данными из data-service.
- Добавлен HTTP-клиент для интеграции с Data Service (`data_service_client`)
- Добавлены конфиги

#### Изменено

- Flow Selection Service теперь запрашивает данные пользователя у микросервиса **Data Service** вместо хранения клиентов в памяти. Сервис выполняет HTTP GET-запрос к эндпоинту Data Service (`GET /api/v1/user-data?phone=<phone>`) для получения профиляпо номеру телефона и на основе этих данных выбирает набор доступных продуктов.
- Сервис использует асинхронные функции

--- 

### 14.10.2025

#### Добавлено
- Сервис `ProductService` для получения продуктов с учётом типа пользователя (`pioneer`/`repeater`).
- Протокол `ProductRepositoryProtocol` для абстракции работы с продуктами.
- Набор дефолтных продуктов для повторных пользователей (`REPEATER_DEFAULT_PRODUCTS`).

#### Изменено 
- Обновлены тесты, чтобы учитывать появление `ProductRepositoryProtocol`, нового сервиса и удаление метода `is_pioneer`.

#### Удалено 
- Метод `is_pioneer` из `ProductRepository` и соответствующая логика определения типа пользователя. Теперь определение `FlowType` вынесено в сервис `ProductService`, что разделяет ответственность репозитория и бизнес-логики.
- Удален файл `product.py` за его ненадобностью и повторением логики.

--- 

### 01.10.2025

#### Изменено
- Файл `service.py` перенесён в папку `app`.
- В схеме `Product` тип поля `interest_rate_daily` изменён с `float` на `Decimal` в файлах:
  - `data_sources/product.py`
  - `app/api/v1/schemas/product.py`
- В функцию `get_flow_for_phone` (`app/services/product.py`) добавлен параметр `repoProduct` для подмены репозитория в тестах.

#### Добавлено
- Unit-тесты для бизнес-логики (`get_flow_for_phone`, `ProductRepository`).
- Интеграционные тесты для эндпоинта `/api/v1/products/`.
- Проверка валидации номера телефона (корректные и некорректные варианты).
- Тестовые фикстуры: `test_repo`, `expected_products`, тестовый номер телефона.
- Покрытие сценариев:
  - новый клиент (`pioneer`),
  - повторный клиент (`repeater`),
  - получение списка доступных продуктов,
  - добавление клиента в репозиторий.
- Поддержка статической типизации через **mypy**.
- Форматирование и линтинг кода с помощью **Ruff**.
- Настройка CI/CD с использованием GitLab Runner.

---

### 28.09.2025

#### Добавлено
- Эндпоинт `POST /api/v1/products/` для определения типа клиента по номеру телефона.
- Pydantic-схемы:
  - `PhoneRequest` — входной запрос (номер телефона),
  - `FlowResponse` — ответ (тип клиента + список продуктов),
  - `Product` — описание кредитного продукта.
- Валидация номера телефона: должен начинаться с `7` и содержать ровно 11 цифр.
- Стандартный список кредитных продуктов для новых клиентов; пустой список — для повторных.
- Базовая структура проекта:
  - `app/api/v1/schemas/` — модели,
  - `app/api/v1/routes/` — маршруты,
  - `app/data_sources/product.py` — источник данных,
  - `app/services/` — бизнес-логика,
  - `app/service.py` — FastAPI-приложение.
