# ПР № 5. Сервис

Студент: Раднаев (участник Б)  
Группа: ДЭ 15-25  
Профиль: sii  
Тема: shop  
Статус: готово

## Запуск
```bash
uvicorn src.app.main:app --reload
```

## Сценарии
| Метод и путь | Файл и функция | Коды |
|---|---|---|
| GET /health | src/app/main.py `health` | 200 |
| POST /orders | main.py `create_order`, `count_total` | 201, 422 |
| GET /orders | main.py `list_orders` | 200, 422 |
| GET /orders/{id} | main.py `get_order`, `find_order` | 200, 404 |
| POST /orders/{id}/payment | main.py `pay_order` | 201, 200, 404, 409, 422 |
| POST /fake/payments/{id}/confirm | main.py `confirm_payment` | 200, 404, 409 |
| POST /orders/{id}/cancel | main.py `cancel_order` | 200, 404, 409 |

## Где лежат данные
Товары читаются из `data/products.json`. Заказы, платежи и ключи лежат в словарях в памяти (`src/app/store.py`) и пропадают при перезапуске. Запускать одним процессом.

**Оговорка:** ключи API, роли и фильтр владельца появятся в ПР № 9. Сейчас сервис не отвечает 401/403, а список показывает все заказы. Не выставлять в интернет.

## Повтор
`src/app/main.py`, строка 67: `if idempotency_key in IDEMPOTENCY:` — возвращается сохранённый платёж с кодом 200. Проверка стоит до проверки статуса.

## Коллекция на порту 8000 (baseUrl = http://127.0.0.1:8000, прогон newman)
| № | Ожидали по контракту | Получили |
|---|---|---|
| 1 | 200 | 200 |
| 2 | 201 | 201 |
| 3 | 422 | 422 |
| 4 | 200 | 200 |
| 5 | 409 | 409 |
| 6 | 401 | 200: ключи появятся в ПР № 9 (тест красный, это ожидаемо) |

## Проверки curl
```bash
curl -i http://127.0.0.1:8000/health
# 200 {"status":"ok"}
curl -i -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" -d '{"items":[{"product_id":"p-noprice","quantity":1}]}'
# 422 price_unavailable
```
В Windows PowerShell пишите `curl.exe` и выполняйте из Git Bash, если кавычки JSON ломаются.
