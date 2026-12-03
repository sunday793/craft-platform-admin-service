# Craft Platform Admin Service

Admin REST API платформы ремесленных образовательных программ.

Сервис отвечает за регистрацию специалистов, создание и публикацию программ, привязку материалов и агрегацию статистики. Каталог и работа специалиста с готовым контентом обслуживаются отдельным сервисом и в это тестовое не входят.

---

## Быстрый старт

Требуется Docker и Docker Compose.

```bash
cp .env.example .env
docker compose up
```

Приложение поднимется на `http://localhost:8000`. При старте контейнер `app`:
1. применяет миграции Alembic (`alembic upgrade head`),
2. выполняет seed-скрипт (`python -m scripts.seed`),
3. запускает uvicorn.

Swagger: `http://localhost:8000/docs`, health-check: `GET /health`.

### Тестовый администратор (из seed)

| Поле | Значение |
|---|---|
| Email | `admin@example.com` |
| Пароль | `admin12345` |

Демо-специалисты: `lib@example.com`, `ped@example.com`, `soc@example.com` (пароль `specialist123`).

### Воспроизведение примера статистики

После чистого запуска `GET /api/v1/stats/overview` отдаёт значения из ТЗ:

```json
{
  "programs_total": 3,
  "programs_published": 2,
  "specialists_total": 3,
  "sessions_total": 3,
  "participants_total": 31,
  "top_programs": [
    {"program_id": "prg_pine_9_11", "sessions": 2, "participants": 24},
    {"program_id": "prg_oak_7_9", "sessions": 1, "participants": 7}
  ]
}
```

Если БД уже использовалась и в ней остались ручные записи — сбросьте её и поднимите заново:

```bash
docker compose down -v
docker compose up --build
```

---

## Запуск тестов

Тесты используют отдельную БД `db_test` (сервис `db_test` в compose) и гоняются внутри контейнера `app`:

```bash
docker compose exec app pytest tests -q
```

Покрыто (минимум по ТЗ):
- ролевой доступ — `403` для не-админа,
- жизненный цикл программы: черновик → опубликована,
- повторная публикация — `409`,
- дубликат email — `409`,
- материал к черновику — `409`,
- чистые расчёты статистики без HTTP и БД (`tests/test_stats_calc.py`).

---

## Стек и почему

| Технология | Зачем |
|---|---|
| Python 3.11 | Требование ТЗ, современный синтаксис типов. |
| FastAPI | Быстрый REST, автодокументация OpenAPI, dependency injection для RBAC и сессий БД. |
| SQLAlchemy 2.0 | Явные модели, типизированные `Mapped`, удобная работа с сессиями. |
| PostgreSQL 16 | Требование ТЗ, надёжная реляционная БД. |
| Alembic | Версионирование схемы, воспроизводимые миграции. |
| Pydantic v2 | Валидация входных данных и сериализация ответов. |
| bcrypt | Хэширование паролей (пароль не хранится в открытом виде). |
| PyJWT | Выдача и проверка access-токенов. |
| pytest + httpx (TestClient) | Интеграционные тесты API и юнит-тесты расчётов. |
| Docker Compose | Запуск одной командой: приложение + две БД. |

Управление зависимостями — `pip` + `requirements.txt`.

---

## Архитектура

```
app/
├── api/v1/          # HTTP-слой: роутеры, приём запросов, коды ответов
├── services/        # бизнес-логика: правила, проверки, переходы статусов
├── calculations/    # чистые детерминированные функции (без БД и HTTP)
├── models/          # SQLAlchemy-модели
├── schemas/         # Pydantic-схемы (валидация и сериализация)
├── core/            # конфиг, безопасность, зависимости (get_db, require_admin)
└── db/              # engine, session, Base
```

### Где расчёты

Вся агрегация статистики вынесена в `app/calculations/stats.py`:
- `count_programs`, `count_sessions_and_participants`, `top_programs`, `build_overview`;
- функции **чистые и детерминированные**: на вход — простые структуры (`SessionRecord`, списки статусов), на выход — числа/словари;
- не импортируют SQLAlchemy и FastAPI, тестируются без поднятия HTTP и БД (`tests/test_stats_calc.py`).

Сервис `app/services/stats_service.py` только достаёт сырые данные из БД и передаёт их в расчётный модуль — логики агрегации в нём нет.

### Где доступ к данным

- `app/db/` — engine и фабрика сессий;
- `app/models/` — таблицы `users`, `programs`, `materials`, `sessions`;
- сервисы (`app/services/*`) — единственное место, где выполняются запросы к БД;
- API-слой не работает с БД напрямую: он вызывает сервисы.

### Ролевой доступ

- JWT содержит только `sub` (id пользователя), `iat`, `exp`. Роль **не кладётся в токен** — это исключает подделку прав через payload.
- `get_current_user` (`app/core/deps.py`) декодирует токен и загружает пользователя из БД.
- `require_admin` проверяет `is_admin = True`, иначе `403`.
- Админские маршруты (`POST /programs`, `PUT /programs/{id}/publish`, `POST /materials`, `GET /stats/overview`) защищены `Depends(require_admin)`.
- `POST /auth/login` выдаёт токен любому специалисту; тестовый админ создаётся seed-скриптом.

### Жизненный цикл программы

- При создании статус — `черновик`.
- `PUT /programs/{id}/publish`:
  - `404`, если программы нет;
  - `409`, если уже `опубликована`;
  - `400` со списком `missing_fields`, если пусты `scenario`, `safety_instructions`, `description`;
  - иначе статус → `опубликована`.
- Материалы можно привязывать только к опубликованной программе: иначе `409`; если программы нет — `404`.

---

## API

Базовый префикс: `/api/v1`.

| Метод | Путь | Доступ | Успех | Ошибки |
|---|---|---|---|---|
| POST | `/auth/register` | публичный | `201` | `409` дубликат email, `422` валидация |
| POST | `/auth/login` | публичный | `200` | `401` неверные данные |
| POST | `/programs` | админ | `201` | `403`, `422` |
| PUT | `/programs/{id}/publish` | админ | `200` | `400`, `403`, `404`, `409` |
| POST | `/materials` | админ | `201` | `403`, `404`, `409`, `422` |
| GET | `/stats/overview` | админ | `200` | `401`, `403` |

Коды ответов соответствуют ТЗ: `400`, `401`, `403`, `404`, `409`, `422`.

---

## Переменные окружения (`.env.example`)

| Переменная | Назначение | Пример |
|---|---|---|
| `DATABASE_URL` | Подключение к основной БД | `postgresql+psycopg2://craft:craft@db:5432/craft` |
| `TEST_DATABASE_URL` | Подключение к тестовой БД | `postgresql+psycopg2://craft:craft@db_test:5432/craft_test` |
| `JWT_SECRET_KEY` | Секрет подписи JWT | `change-me-demo-secret` |
| `JWT_ALGORITHM` | Алгоритм подписи | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Время жизни токена | `60` |
| `APP_ENV` | Окружение | `local` |
| `BOOTSTRAP_ADMIN_EMAIL` | Email админа для seed | `admin@example.com` |
| `BOOTSTRAP_ADMIN_PASSWORD` | Пароль админа для seed | `admin12345` |

В репозиторий коммитится только `.env.example` с безопасными демонстрационными значениями. Реальный `.env` — в `.gitignore`.

---

## Seed-данные

`scripts/seed.py` идемпотентен: создаёт недостающих пользователей/программы/сессии по уникальным ключам (`email`, `code`), не удаляя чужие данные.

Создаётся:
- администратор из `BOOTSTRAP_ADMIN_*`;
- 3 специалиста (библиотекарь, педагог, сотрудник соцучреждения);
- 3 программы: `prg_pine_9_11` и `prg_oak_7_9` — опубликованы, `prg_birch_draft` — черновик;
- 3 сессии: 2 по 12 участников для `prg_pine_9_11`, 1 на 7 участников для `prg_oak_7_9` (итого 31).

Это обеспечивает воспроизведение примера из ТЗ сразу после `docker compose up`.

---

## Структура репозитория

```
.
├── app/                # исходный код сервиса
├── alembic/            # миграции
├── scripts/seed.py     # демо-данные
├── tests/              # pytest
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── pytest.ini          # конфиг pytest (testpaths)
└── README.md
```