# Контрольная работа №5

FastAPI-приложение для контрольной работы №5. В проекте реализованы REST API
для задач, маршруты пользователей и администратора, WebSocket-комнаты,
интеграционные тесты и запуск через Docker.

## Структура проекта

```text
app/
  main.py
  dependencies.py
  schemas.py
  storage.py
  websocket.py
  routers/
    tasks.py
    users.py
    admin.py
tests/
  conftest.py
  test_tasks.py
  test_dependencies_and_routing.py
  test_health.py
  test_websocket.py
```

## Локальный запуск

Создать виртуальное окружение и установить зависимости:

```bash
python -m venv .venv
pip install -r requirements.txt
```

Запустить приложение:

```bash
uvicorn app.main:app --reload
```

Документация Swagger UI будет доступна по адресу:

```text
http://127.0.0.1:8000/docs
```

Проверка состояния приложения:

```bash
curl http://127.0.0.1:8000/health
```

## Запуск тестов

```bash
pytest
```

Если команда `pytest` не видит локальный пакет `app`, используйте:

```bash
python -m pytest
```

## Запуск в Docker

Собрать образ и запустить контейнер:

```bash
docker compose up --build
```

Сервис будет доступен на порту `8000`.

Пример проверки API задач:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Для пустого хранилища ответ будет таким:

```json
[]
```

В Docker маршрут `/health` возвращает:

```json
{
  "status": "ok",
  "env": "docker"
}
```

## Основные маршруты

Маршруты задач:

- `POST /tasks`
- `GET /tasks`
- `GET /tasks/{task_id}`
- `PATCH /tasks/{task_id}/status`
- `DELETE /tasks/{task_id}`

Маршруты пользователей:

- `GET /users/me`
- `GET /users/{user_id}`

Маршруты администратора:

- `GET /admin/stats`
- `DELETE /admin/tasks/{task_id}`

Дополнительные маршруты:

- `GET /health`
- `GET /rooms/{room_id}/users`
- `WebSocket /ws/rooms/{room_id}?username=alice`

## Заголовки авторизации

Для обычного пользователя используются заголовки:

```http
X-User-Id: 10
X-User-Role: user
```

Для доступа к административным маршрутам нужна роль `admin`:

```http
X-User-Id: 1
X-User-Role: admin
```
