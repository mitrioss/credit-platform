# Scoring Service

Микросервис для скоринга **новых клиентов (pioneer)**: на основе данных пользователя и списка доступных кредитных продуктов принимает решение об одобрении и возвращает подходящий продукт.

## 📁 Структура проекта

Примерная структура каталога `scoring-service` (основные файлы и папки):

```text
scoring-service/
├─ README.md
├─ src/
│  └─ app/
│     ├─ service.py              # точка входа сервиса
│     ├─ api/
│     │  └─ v1/
│     │     ├─ routers/          # HTTP-роутеры
│     │     └─ schemas/          # Pydantic-схемы запросов/ответов
│     ├─ data_sources/
│     │  ├─ protocols/           # интерфейсы репозиториев
│     │  └─ repositories/        # реализации доступа к данным
│     ├─ domain/                 # доменные сущности (loan_record)
│     └─ services/               # бизнес-логика скоринга
└─ tests/                        # unit и integration тесты
```

Примечание: при старте приложения локальная/тестовая база данных автоматически заполняется тестовыми данными (пользователями).

## 🎯 Функционал

- Принимает POST-запрос с данными пользователя и списком продуктов.
- Скоринг новых клиентов (pioneer):
  - Проверяет на немедленный отказ:
    - Возраст меньше 18
    - Ежемесячный доход
    - Статус занятости
  - Оценивает пользователя по правилам:
    - Возраст
    - Доход (в рублях → конвертируется в копейки)
    - Тип занятости (`freelance`, `full_time`, `jobless`)
    - Наличие недвижимости
  - Начисляет баллы и определяет уровень продукта:
    - **5–6 баллов** → `MicroLoan`
    - **7–8 баллов** → `QuickMoney`
    - **9+ баллов** → `ConsumerLoan`
  - Возвращает **лучший подходящий продукт** из переданного списка.
  - При **одобрении** сохраняет профиль пользователя и добавляет запись о кредите в локальное хранилище (в памяти).
  - При **отказе** — профиль не сохраняется.
- Скоринг повторных клиентов (repeater):
  - Ищет пользователя в репозитории по телефону.
  - Проверяет на немедленный отказ:
    - Возраст меньше 18
    - просроченные кредиты или открытые кредиты старше 180 дней.
  - Оценивает пользователя по правилам:
    - Возраст
    - Доход (в рублях → конвертируется в копейки)
    - Тип занятости (`freelance`, `full_time`, `jobless`)
    - Наличие недвижимости
    - Сумма последнего кредита
    - "Возраст" истории
  - Начисляет баллы и определяет уровень продукта:
    - **6–7 баллов** → `LoyaltyLoan`
    - **8–9 баллов** → `AdvantagePlus`
    - **10+ баллов** → `PrimeCredit`
  - При **одобрении** добавляет запись о кредите в локальное хранилище (в памяти).
  - При отказе — никаких изменений в репозитории нет.


## 📥 Запрос для нового клиента

```http
POST /api/v1/scoring/pioneer
Content-Type: application/json

{
  "user": {
    "phone": "79123456789",
    "age": 30,
    "monthly_income": 10000000,
    "employment_type": "full_time",
    "has_property": true
  },
  "products": [
    {
      "name": "MicroLoan",
      "max_amount": 50000000,
      "term_days": 180,
      "interest_rate_daily": "0.5"
    },
    {
      "name": "ConsumerLoan",
      "max_amount": 2000000,
      "term_days": 1800,
      "interest_rate_daily": "0.3"
    }
  ]
}
```

## 📥 Запрос для повторного клиента

```http
POST /api/v1/scoring/repeater
Content-Type: application/json

{
  "phone": "79990000002",
  "products": [
    {
      "name": "LoyaltyLoan", 
      "max_amount": 5000000, 
      "term_days": 60, 
      "interest_rate_daily": 1.8
    },
    {
      "name": "AdvantagePlus", 
      "max_amount": 12000000, 
      "term_days": 90, 
      "interest_rate_daily": 1.6
    },
    {
      "name": "PrimeCredit", 
      "max_amount": 1500000, 
      "term_days": 120, 
      "interest_rate_daily": 1.4
    }
  ]
}
```

## 🧪 Примеры тестовых данных

Ниже — точные примеры пользователей и их займов, которые создаются при вызове заполнителя репозитория (`populate_repository`) в `src/app/data_sources/repositories/user_repository.py`.

- Пользователь 1:
  - phone: `79990000001`
  - age: `28`
  - monthly_income: `120_000_00` (в копейках — 120 000.00 руб.)
  - employment_type: `full_time`
  - has_property: `True`
  - Займы:
    - Product(name=`ConsumerLoan`, max_amount=`50_000_00`, term_days=`30`, interest_rate_daily=`25`)

- Пользователь 2:
  - phone: `79990000002`
  - age: `35`
  - monthly_income: `85_000_00` (в копейках — 85 000.00 руб.)
  - employment_type: `freelance`
  - has_property: `False`
  - Займы:
    - Product(name=`QuickMoney`, max_amount=`10_000_00`, term_days=`60`, interest_rate_daily=`50`)
    - Product(name=`PrimeCredit`, max_amount=`300_000_00`, term_days=`140`, interest_rate_daily=`5`)

- Пользователь 3:
  - phone: `79990000003`
  - age: `42`
  - monthly_income: `11_000_00` (в копейках — 11 000.00 руб.)
  - employment_type: `jobless`
  - has_property: `True`
  - Займы:
    - Product(name=`LoyaltyLoan`, max_amount=`500_000_00`, term_days=`180`, interest_rate_daily=`15`)

Эти записи создаются программно в `populate_repository(repo: UserRepository)` при инициализации локального репозитория.
