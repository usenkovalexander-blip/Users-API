# Users API

REST-сервис для управления пользователями с реализациями на **FastAPI**, **Flask** и **Go**.

**Репозиторий:** https://github.com/usenkovalexander-blip/Users-API

## Быстрый старт

```bash
git clone https://github.com/usenkovalexander-blip/Users-API.git
cd Users-API

# Docker (рекомендуется)
docker compose up --build go

# Проверка API
python scripts/test_endpoints.py --url http://127.0.0.1:8080
```

| Реализация | Порт | Запуск |
|------------|------|--------|
| FastAPI    | 8000 | `docker compose up --build fastapi` |
| Flask      | 5000 | `docker compose up --build flask` |
| Go         | 8080 | `docker compose up --build go` |

## Реализации

- **Python / FastAPI** — `api.py` + `utils.py`, порт `8000`
- **Python / Flask** — `flask_api.py` + `utils.py`, порт `5000`
- **Go** — `go-server/`, порт `8080`

Все версии предоставляют одинаковый REST API, используют SQLite и совместимый формат хранения паролей.

## Возможности

- Создание пользователей с тегами
- Поиск пользователя по имени
- Хранение паролей с PBKDF2-HMAC-SHA256
- Отслеживание активных пользователей в памяти (до 5 последних)

## Документация API

Спецификация **OpenAPI 3.1**: [`openapi.yaml`](openapi.yaml)

Просмотр в Swagger UI:

- Онлайн: https://editor.swagger.io/ → File → Import file → `openapi.yaml`
- Локально (FastAPI): http://127.0.0.1:8000/docs (генерируется автоматически из кода)

## Структура проекта

```
Users-API/
├── api.py                  # REST API (FastAPI)
├── flask_api.py            # REST API (Flask)
├── utils.py                # Бизнес-логика (Python)
├── requirements.txt        # Зависимости Python
├── openapi.yaml            # OpenAPI 3.1 спецификация API
├── GO-PYTHON.md            # Сравнение Go и Python
├── SECURITY.md             # Политика безопасности
├── LICENSE                 # MIT License
├── .env.example            # Пример переменных окружения
├── .gitignore              # Исключения для Git (секреты, БД)
├── Dockerfile              # Docker-образ Python (FastAPI / Flask)
├── docker-compose.yml      # Запуск всех сервисов (локальная сборка)
├── docker-compose.hub.yml  # Запуск с образов Docker Hub
├── scripts/
│   ├── test_endpoints.py   # Проверка всех эндпоинтов
│   ├── test_api.sh         # Обёртка для Linux / macOS
│   └── test_api.ps1        # Обёртка для Windows
├── go-server/              # REST API (Go)
│   ├── cmd/server/           # Точка входа
│   │   └── main.go
│   └── internal/
│       ├── config/           # Константы и конфигурация
│       ├── models/           # Модели данных (DTO)
│       ├── store/            # Работа с БД и хранилищем
│       ├── handler/          # HTTP-обработчики
│       ├── router/           # Маршруты
│       ├── password/         # Хеширование паролей
│       └── httputil/         # HTTP-утилиты (JSON-ответы)
├── users.db                # SQLite (создаётся локально, в Git не попадает)
└── passwords.txt           # Хеши паролей (создаётся локально, в Git не попадает)
```

---

## Docker

### Требования

- Docker
- Docker Compose

### Запуск всех сервисов

```bash
docker compose up --build
```

| Сервис  | URL |
|---------|-----|
| FastAPI | http://127.0.0.1:8000 |
| Flask   | http://127.0.0.1:5000 |
| Go      | http://127.0.0.1:8080 |

Данные (`users.db`, `passwords.txt`) сохраняются в Docker volume `users-data`.

### Запуск одного сервиса

```bash
# только FastAPI
docker compose up --build fastapi

# только Flask
docker compose up --build flask

# только Go
docker compose up --build go
```

### Запуск в фоне (сервер)

```bash
docker compose up --build -d
docker compose ps
docker compose logs -f fastapi
```

### Остановка

```bash
docker compose down
```

Переменная окружения `DATA_DIR` задаёт каталог для БД и файла паролей (в Docker: `/data`).

### Docker Hub (перенос на сервер)

Файл [`docker-compose.hub.yml`](docker-compose.hub.yml) запускает проект из готовых образов — без исходников и без сборки на сервере.

#### Что установить на Windows 11

| Программа | Назначение |
|-----------|------------|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Сборка, запуск и публикация образов |
| [Аккаунт Docker Hub](https://hub.docker.com/signup) | Хранение образов (бесплатный план) |

На сервере (VPS) достаточно **Docker** и **Docker Compose** — Python и Go устанавливать не нужно.

#### Публикация образов (на вашем ПК)

Замените `YOUR_USERNAME` на логин Docker Hub.

```bash
docker login

# FastAPI
docker build -t YOUR_USERNAME/users-api-fastapi:1.0.0 .
docker push YOUR_USERNAME/users-api-fastapi:1.0.0

# Flask
docker build -t YOUR_USERNAME/users-api-flask:1.0.0 .
docker push YOUR_USERNAME/users-api-flask:1.0.0

# Go
docker build -t YOUR_USERNAME/users-api-go:1.0.0 ./go-server
docker push YOUR_USERNAME/users-api-go:1.0.0
```

PowerShell (Windows):

```powershell
docker login

docker build -t YOUR_USERNAME/users-api-fastapi:1.0.0 .
docker push YOUR_USERNAME/users-api-fastapi:1.0.0

docker build -t YOUR_USERNAME/users-api-flask:1.0.0 .
docker push YOUR_USERNAME/users-api-flask:1.0.0

docker build -t YOUR_USERNAME/users-api-go:1.0.0 .\go-server
docker push YOUR_USERNAME/users-api-go:1.0.0
```

#### Запуск на сервере

1. Скопируйте на сервер файл `docker-compose.hub.yml`.
2. Замените `YOUR_USERNAME` на ваш логин Docker Hub.
3. Выполните:

```bash
docker compose -f docker-compose.hub.yml pull
docker compose -f docker-compose.hub.yml up -d
docker compose -f docker-compose.hub.yml ps
```

Запуск одного сервиса:

```bash
docker compose -f docker-compose.hub.yml up -d fastapi
```

Проверка:

```bash
curl http://127.0.0.1:8000/health
```

#### Обновление версии на сервере

После изменений в коде соберите образ с новым тегом (например, `1.0.1`), обновите тег в `docker-compose.hub.yml` и на сервере:

```bash
docker compose -f docker-compose.hub.yml pull
docker compose -f docker-compose.hub.yml up -d
```

---

## Проверка эндпоинтов

Скрипт последовательно вызывает все 6 эндпоинтов API.

### Python (кроссплатформенно)

```bash
# FastAPI (порт 8000)
python scripts/test_endpoints.py --url http://127.0.0.1:8000

# Flask (порт 5000)
python scripts/test_endpoints.py --url http://127.0.0.1:5000

# Go (порт 8080)
python scripts/test_endpoints.py --url http://127.0.0.1:8080
```

### Windows (PowerShell)

```powershell
.\scripts\test_api.ps1
.\scripts\test_api.ps1 -Url http://127.0.0.1:8080
```

### Linux / macOS

```bash
chmod +x scripts/test_api.sh
./scripts/test_api.sh
./scripts/test_api.sh http://127.0.0.1:5000
```

При успехе скрипт выведет `All endpoint checks passed.` и завершится с кодом `0`.

---

## Python-серверы

### Требования

- Python 3.10+
- Зависимости из `requirements.txt`

### Установка

```bash
git clone https://github.com/usenkovalexander-blip/Users-API.git
cd Users-API

python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### FastAPI (порт 8000)

```bash
uvicorn api:app --reload
```

Сервис: http://127.0.0.1:8000

Интерактивная документация:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

**Примеры запросов:**

```bash
curl -X POST http://127.0.0.1:8000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "alice", "tags": ["vip"], "password": "secret123"}'

curl http://127.0.0.1:8000/users/alice
curl -X POST http://127.0.0.1:8000/users/1/active
curl http://127.0.0.1:8000/active-users
```

### Flask (порт 5000)

```bash
flask --app flask_api run --debug
```

Или напрямую:

```bash
python flask_api.py
```

Сервис: http://127.0.0.1:5000

**Примеры запросов:**

```bash
curl -X POST http://127.0.0.1:5000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "alice", "tags": ["vip"], "password": "secret123"}'

curl http://127.0.0.1:5000/users/alice

curl -X POST http://127.0.0.1:5000/users/1/password \
  -H "Content-Type: application/json" \
  -d '{"password": "new-secret"}'

curl -X POST http://127.0.0.1:5000/users/1/active
curl http://127.0.0.1:5000/active-users
curl http://127.0.0.1:5000/health
```

---

## Go-сервер

### Требования

- Go 1.22+

### Установка зависимостей

```bash
cd go-server
go mod tidy
```

### Запуск

```bash
cd go-server
go run ./cmd/server
```

Или собрать бинарник:

```bash
cd go-server
go build -o users-api ./cmd/server
./users-api        # Linux / macOS
users-api.exe      # Windows
```

Сервис: http://127.0.0.1:8080

Порт можно изменить через переменную окружения:

```bash
# Windows (PowerShell)
$env:PORT="9000"; go run ./cmd/server

# Linux / macOS
PORT=9000 go run ./cmd/server
```

### Примеры запросов (Go, порт 8080)

```bash
curl -X POST http://127.0.0.1:8080/users \
  -H "Content-Type: application/json" \
  -d "{\"name\": \"alice\", \"tags\": [\"vip\"], \"password\": \"secret123\"}"

curl http://127.0.0.1:8080/users/alice

curl -X POST http://127.0.0.1:8080/users/1/password \
  -H "Content-Type: application/json" \
  -d "{\"password\": \"new-secret\"}"

curl -X POST http://127.0.0.1:8080/users/1/active
curl http://127.0.0.1:8080/active-users
curl http://127.0.0.1:8080/health
```

### Структура Go-проекта

| Пакет / файл       | Назначение                                              |
|--------------------|---------------------------------------------------------|
| `cmd/server`       | Точка входа: инициализация и запуск HTTP-сервера        |
| `internal/config`  | Пути к файлам, лимиты, адрес сервера (`PORT`)           |
| `internal/models`  | Модели данных: User, запросы и ответы API               |
| `internal/store`   | SQLite, пароли, список активных пользователей           |
| `internal/handler` | HTTP-обработчики и валидация запросов                 |
| `internal/router`  | Регистрация маршрутов                                   |
| `internal/password`| PBKDF2-хеширование паролей                              |
| `internal/httputil`| Утилиты для JSON-ответов и ошибок                       |

### Методы `store.Store`

| Метод                        | Описание                                          |
|------------------------------|---------------------------------------------------|
| `InitDB()`                   | Создаёт таблицу `users`, если её ещё нет          |
| `AddUser(name, tags)`        | Добавляет пользователя, возвращает ID             |
| `GetUserByName(name)`        | Возвращает пользователя или `ErrUserNotFound`     |
| `StorePassword(id, password)`| Сохраняет хеш пароля в `passwords.txt`            |
| `SetActive(id)`              | Добавляет ID в список активных пользователей      |
| `GetActiveUsers()`           | Возвращает копию списка активных ID               |

---

## API (общий для всех реализаций)

Базовые URL:

- FastAPI: `http://127.0.0.1:8000`
- Flask: `http://127.0.0.1:5000`
- Go: `http://127.0.0.1:8080`

### `GET /health`

Проверка состояния сервиса.

**Ответ `200 OK`:**

```json
{
  "status": "ok"
}
```

---

### `POST /users`

Создание нового пользователя.

**Тело запроса:**

```json
{
  "name": "alice",
  "tags": ["vip"],
  "password": "secret123"
}
```

| Поле       | Тип            | Обязательное | Описание                                      |
|------------|----------------|--------------|-----------------------------------------------|
| `name`     | string         | да           | Имя пользователя (1–100 символов), уникальное |
| `tags`     | array[string]  | нет          | Список тегов (по умолчанию `[]`)              |
| `password` | string         | нет          | Пароль; если указан — сохраняется в файл      |

При создании пользователя к переданным тегам автоматически добавляется тег `"new"`.

**Ответ `201 Created`:**

```json
{
  "id": 1
}
```

**Ошибки:**

| Код | Причина                              |
|-----|--------------------------------------|
| 400 | Невалидные данные запроса (Flask, Go) |
| 409 | Пользователь с таким именем уже есть |
| 422 | Невалидные данные запроса (FastAPI)   |
| 500 | Внутренняя ошибка сервера            |

---

### `GET /users/{name}`

Получение пользователя по имени.

**Ответ `200 OK`:**

```json
{
  "id": 1,
  "name": "alice",
  "tags": ["vip", "new"]
}
```

**Ошибки:**

| Код | Причина                |
|-----|------------------------|
| 404 | Пользователь не найден |

---

### `POST /users/{user_id}/password`

Сохранение или обновление пароля пользователя.

**Тело запроса:**

```json
{
  "password": "new-secret"
}
```

**Ответ `204 No Content`**

---

### `POST /users/{user_id}/active`

Отметить пользователя как активного. Список активных пользователей хранится в памяти и ограничен 5 записями.

**Ответ `204 No Content`**

---

### `GET /active-users`

Получить список ID активных пользователей.

**Ответ `200 OK`:**

```json
{
  "user_ids": [1, 3, 5]
}
```

---

## Хранение данных

- **Пользователи** — SQLite (`users.db`), таблица `users` с полями `id`, `name`, `tags` (JSON).
- **Пароли** — текстовый файл `passwords.txt` в формате `user_id:salt$hash`.
- **Активные пользователи** — in-memory список, сбрасывается при перезапуске.

Файлы `users.db` и `passwords.txt` создаются в рабочей директории процесса (корень проекта для Python, `go-server/` при запуске из этой папки).

## Безопасность

### Реализовано в коде

- SQL-запросы параметризованы (защита от SQL-инъекций).
- Пароли хешируются через PBKDF2-HMAC-SHA256 (100 000 итераций, случайная соль).
- Доступ к списку активных пользователей защищён мьютексом (`threading.Lock` / `sync.Mutex`).

### Что не попадает в Git (`.gitignore`)

| Файл / каталог | Причина |
|----------------|---------|
| `.env` | Секреты и локальная конфигурация |
| `users.db` | Данные пользователей |
| `passwords.txt` | Хеши паролей |
| `data/` | Каталог данных Docker |
| `.venv/`, `__pycache__/` | Локальное окружение Python |

Перед первым запуском скопируйте `.env.example` в `.env` (опционально):

```bash
cp .env.example .env
```

Подробнее: [`SECURITY.md`](SECURITY.md)

### Перед production

- Добавьте аутентификацию и HTTPS.
- Не публикуйте порты API напрямую в интернет без reverse proxy.
- Используйте Docker Hub Access Token вместо пароля при `docker login`.
- Не храните токены в репозитории.

## Python: использование без API

```python
import utils

utils.init_db()
user_id = utils.add_user("bob", tags=["admin"])
utils.store_password(user_id, "mypassword")

user = utils.get_user_by_name("bob")
print(user)  # {'id': 1, 'name': 'bob', 'tags': ['admin', 'new']}
```

## Ограничения

- Список активных пользователей не персистентен — теряется при перезапуске.
- Пароли хранятся в отдельном файле, а не в базе данных.
- Нет аутентификации и авторизации на уровне API.
- Go- и Flask-версии не предоставляют Swagger UI (в отличие от FastAPI).
- Для production рекомендуется заменить PBKDF2 на `bcrypt` или `argon2` и перенести пароли в БД.

## Лицензия

MIT — см. [`LICENSE`](LICENSE).
