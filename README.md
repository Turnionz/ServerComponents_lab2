# RESTful API обліку витрат (In-Memory) та Bruno Collection (Лабораторна робота №2)
Виконав: Зайцев Антон ІО-46

Серверний застосунок на базі **Python (Flask + Gunicorn)** із реалізацією RESTful API для сутностей `User`, `Category` та `Record` зі збереженням даних в оперативній пам'яті та колекцією запитів у форматі **Bruno OpenCollection**.

## Запуск проєкту

```bash
docker compose up -d --build
```

Зупинка контейнера:
```bash
docker compose down
```

## Ендпоінти REST API

| Метод | Шлях | Опис | Коди відповіді |
| :--- | :--- | :--- | :--- |
| `GET` | `/users` | Отримати список усіх користувачів | `200` |
| `GET` | `/user/<user_id>` | Отримати користувача за ID | `200`, `404` |
| `POST` | `/user` | Створити користувача (`{"name": "..."}`) | `201`, `400` |
| `DELETE` | `/user/<user_id>` | Видалити користувача | `204`, `404` |
| `GET` | `/category` | Отримати список усіх категорій | `200` |
| `POST` | `/category` | Створити категорію (`{"name": "..."}`) | `201`, `400` |
| `DELETE` | `/category/<category_id>` | Видалити категорію | `204`, `404` |
| `POST` | `/record` | Створити запис витрат (`user_id`, `category_id`, `amount`) | `201`, `400`, `404` |
| `GET` | `/record/<record_id>` | Отримати запис витрат за ID | `200`, `404` |
| `DELETE` | `/record/<record_id>` | Видалити запис витрат | `204`, `404` |
| `GET` | `/record?user_id=X&category_id=Y` | Фільтрація записів (хоча б один параметр обов'язковий) | `200`, `400` |
| `GET` | `/healthz/live` | Liveness probe | `200` |
| `GET` | `/healthz/ready` | Readiness probe | `200` |

## Тестування через Bruno

1. Відкрийте **Bruno**. 
2. Натисніть **Open Collection** та вкажіть папку `bruno_collection/` з кореня цього репозиторію.
3. У правому верхньому куті оберіть середовище **`Local`** (`baseUrl = http://localhost:8080`).
4. Виконуйте запити у послідовності: `Create User` → `Create Category` → `Create Record` → `Get Records Filtered` / `Get Records Missing Params (400)`. `DELETE` запити виконуйте останніми.
