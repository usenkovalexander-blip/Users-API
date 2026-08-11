# Go и Python: что, где и зачем

Сразу важная оговорка: **Go не «лучше» Python во всём**. Это разные инструменты. Python удобнее для быстрой разработки и прототипов; Go сильнее там, где нужны скорость, предсказуемость и простое развёртывание.

---

## Где Go сильнее Python

### 1. Скорость выполнения

Go компилируется в один бинарный файл — машинный код. Python интерпретируется (или частично компилируется), и на каждом шаге работает виртуальная машина.

Для Users API из этого проекта разница на маленькой нагрузке почти незаметна. Но при тысячах одновременных запросов Go обычно выдерживает больше на том же железе.

### 2. Параллелизм «из коробки»

В Python из‑за GIL потоки не дают настоящего параллелизма для CPU-задач. В Go есть **goroutines** — лёгкие «зелёные» потоки, ими управляет runtime.

В Go-версии проекта список активных пользователей защищён мьютексом:

```go
type Store struct {
    db          *sql.DB
    activeUsers []int64
    activeMu    sync.Mutex
}
```

В Python это `threading.Lock`, в Go — `sync.Mutex`. Идея та же, но в Go проще масштабировать сервер на много одновременных соединений.

### 3. Один файл — готовая программа

После сборки:

```bash
go build -o users-api ./cmd/server
```

получается один `users-api.exe` без Python, venv и `pip install`. Удобно для Docker, серверов и CI/CD.

### 4. Строгая типизация

Ошибки типов ловятся **на этапе компиляции**, а не в продакшене.

В Python:

```python
user_id = add_user("alice")  # вернулся str вместо int — узнаете только при запуске
```

В Go:

```go
userID, err := store.AddUser(name, tags)  // userID всегда int64, err — ошибка
```

Компилятор не даст передать `string` туда, где ждут `int64`.

### 5. Простой и предсказуемый язык

Go создавали как альтернативу C++/Java: мало «магии», читаемый синтаксис, небольшой набор конструкций. Выучить основы Go часто быстрее, чем все нюансы Python-экосистемы.

---

## Где Python лучше Go

| Задача | Почему Python |
|--------|---------------|
| Быстрый прототип, скрипты | Меньше кода, REPL, богатая stdlib |
| Data Science, ML | NumPy, pandas, PyTorch |
| Автоматизация, парсинг | Быстро написать и запустить |
| Веб с богатой экосистемой | FastAPI + Swagger за минуты |

В **этом проекте** Python-версия (FastAPI/Flask) написана короче и с автодокументацией Swagger. Go-версия — чуть больше кода, зато самодостаточный бинарник и явная структура.

**Вывод:** для учебного API обе версии подходят. Python — быстрее начать; Go — лучше, если нужен быстрый, легко деплоимый сервис под нагрузкой.

---

## Go на примере этого проекта

### Структура Go-сервера

```
go-server/
├── cmd/server/main.go       ← точка входа (как if __name__ == "__main__")
└── internal/
    ├── models/              ← структуры данных (как Pydantic-модели)
    ├── store/               ← бизнес-логика (как utils.py)
    ├── handler/             ← обработчики HTTP (как flask_api.py)
    ├── router/              ← маршруты
    ├── config/              ← настройки
    └── password/            ← утилиты
```

Папка `internal/` — код, который нельзя импортировать из других проектов. Это правило самого Go.

---

## Основы синтаксиса Go

### 1. Пакеты и импорты

Каждый файл начинается с объявления пакета:

```go
package main

import (
    "fmt"
    "log"
    "net/http"

    "users-api/internal/config"
    "users-api/internal/router"
    "users-api/internal/store"
)
```

- `package main` — точка входа, должен быть `func main()`
- `import` — как `import` в Python, но пути жёстче: модуль = папка проекта (`users-api` из `go.mod`)

### 2. Функции

```go
func main() { ... }                          // без параметров и возврата
func New() (*Store, error) { ... }           // возвращает указатель и ошибку
func (s *Store) AddUser(name string, tags []string) (int64, error) { ... }
```

**Методы** — функции, привязанные к типу (как методы класса):

```go
func (s *Store) AddUser(...)      // s — получатель, аналог self в Python
func (h *Handler) CreateUser(...) // h — аналог self
```

### 3. Переменные

```go
name := "alice"                           // короткое объявление, тип выводится автоматически
var payload models.CreateUserRequest      // явный тип
userID, err := store.AddUser(name, tags)  // два возвращаемых значения
```

- `:=` — объявить и присвоить (тип выводится сам)
- `=` — только присвоить уже объявленной переменной

### 4. Структуры (struct) — аналог dataclass / Pydantic

```go
type User struct {
    ID   int64    `json:"id"`
    Name string   `json:"name"`
    Tags []string `json:"tags"`
}
```

Сравнение с Python:

```python
# Python (Pydantic)
class User(BaseModel):
    id: int
    name: str
    tags: list[str]
```

```go
// Go
type User struct {
    ID   int64
    Name string
    Tags []string
}
```

Теги `` `json:"id"` `` — метаданные для JSON (как `Field(alias="id")` в Pydantic).

### 5. Указатели (`*`)

```go
Password *string      // может быть nil (как Optional[str] в Python)
store *store.Store    // указатель на Store
```

- `*T` — указатель на значение типа `T`
- `&x` — взять адрес
- `*p` — разыменовать

В Python всё — ссылки на объекты. В Go можно явно сказать «этого значения может не быть» — `nil` вместо `None`.

Пример из handler:

```go
if payload.Password != nil && *payload.Password == "" {
    // Password передан, но пустой
}
```

### 6. Обработка ошибок — без try/except

В Go **нет исключений**. Функции возвращают ошибку вторым значением:

```go
func main() {
    s, err := store.New()
    if err != nil {
        log.Fatalf("init store: %v", err)
    }
    defer s.Close()
}
```

Паттерн:

```go
result, err := someFunction()
if err != nil {
    // обработать ошибку
    return
}
// использовать result
```

В Python:

```python
try:
    user_id = add_user(name)
except Exception as exc:
    ...
```

В Go ошибки **явные** — их нельзя «пропустить» не заметив (хотя можно проигнорировать через `_`, но это видно в коде).

Свои ошибки:

```go
var (
    ErrUserExists   = errors.New("user already exists")
    ErrUserNotFound = errors.New("user not found")
)
```

Проверка:

```go
if errors.Is(err, store.ErrUserNotFound) {
    // пользователь не найден → 404
}
```

### 7. defer — «сделать в конце»

```go
defer s.Close()
```

Аналог `with` / `finally`: выполнится при выходе из функции. Удобно закрывать файлы, соединения с БД.

### 8. Интерфейсы (interface)

Go использует **неявные** интерфейсы: тип реализует интерфейс, если у него есть нужные методы. Отдельно «implements» писать не нужно.

`http.Handler` — anything с методом `ServeHTTP`. Router возвращает `http.Handler` — стандартный контракт HTTP-сервера.

### 9. Goroutines и sync.Mutex

```go
s.activeMu.Lock()
defer s.activeMu.Unlock()
// безопасная работа с activeUsers
```

`Lock` / `Unlock` — как `with lock:` в Python.

Goroutine (не из этого проекта, но суть):

```go
go doSomething()  // запустить параллельно, без блокировки main
```

---

## Как Go-сервер обрабатывает запрос

Цепочка при `POST /users`:

```
HTTP-запрос
    ↓
router/router.go      — находит маршрут POST /users
    ↓
handler/handler.go    — CreateUser: парсит JSON, валидирует
    ↓
store/store.go        — AddUser: пишет в SQLite
    ↓
password/hash.go      — StorePassword (если пароль передан)
    ↓
httputil/response.go  — WriteJSON с кодом 201
```

Сравнение с Python:

| Go | Python |
|----|--------|
| `router/router.go` | `@app.post("/users")` в Flask |
| `handler/handler.go` | функция `create_user()` |
| `store/store.go` | `utils.add_user()` |
| `models/models.go` | Pydantic `CreateUserRequest` |

Логика та же, организация кода другая: в Go чаще явно разделяют слои.

---

## Ключевые отличия: шпаргалка

| Концепт | Python | Go |
|---------|--------|-----|
| Типы | Динамические | Статические, проверка при компиляции |
| Ошибки | `try/except` | `if err != nil` |
| Классы | `class User:` | `type User struct` + методы |
| None | `None` | `nil` |
| Модули | `import utils` | `import "users-api/internal/store"` |
| Запуск | `python flask_api.py` | `go run ./cmd/server` |
| Зависимости | `pip install` | `go mod tidy` |
| Деплой | Python + venv + pip | один `.exe` файл |

---

## Где Go используют в индустрии

- **Микросервисы и API** — Docker, Kubernetes, облака
- **Инфраструктура** — Docker, Kubernetes, Terraform, Prometheus на Go
- **CLI-утилиты** — `gh`, `hugo`, инструменты на базе Cobra
- **Высоконагруженные бэкенды** — когда важны latency и память
- **Сетевые сервисы** — прокси, балансировщики, очереди

Python остаётся стандартом для ML, скриптов, Django/FastAPI-проектов, где важнее скорость разработки, а не миллисекунды на запрос.

---

## С чего начать, если хотите попробовать Go

1. Установить Go: https://go.dev/dl/
2. В `go-server/` выполнить:

   ```bash
   go mod tidy
   go run ./cmd/server
   ```

3. Открыть `cmd/server/main.go` — точка входа, как `flask_api.py`
4. Пройти по цепочке: `main` → `router` → `handler` → `store`
5. Официальный тур: https://go.dev/tour/ (интерактивный, ~1–2 часа)

---

## Итог для этого проекта

Python и Go делают одно и то же API. Python проще для старта и экспериментов; Go — для понимания compiled-бэкенда, деплоя одним файлом и работы под нагрузкой. Зная Python, основы Go (`struct`, `func`, `err`, `package`) освоить реально за несколько дней.
