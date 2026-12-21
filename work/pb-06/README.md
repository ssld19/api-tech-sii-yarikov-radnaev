# ПР № 6. Клиент (опционально)

Студент: Раднаев (участник Б)  
Группа: ДЭ 15-25  
Профиль: sii  
Тема: shop  
Статус: готово

| Функция | Запрос коллекции | Возврат при успехе | Исключение |
|---|---|---|---|
| `create_order` | № 2, POST /orders | dict заказа | `ClientError` со status=422 |
| `get_order` | чтение заказа (в коллекции нет; GET /orders/{id}) | dict заказа | `ClientError` 404 |
| `pay_order` | № 4–5, оплата | dict платежа | `ClientError` 409 или 422 |

```bash
python -c "from src.client.api_client import create_order; print(create_order('p-mug', 2))"
```
**Сервер выключен:** `ClientError: 0 unavailable: Нет связи с сервером`.
**Таймаут:** `TIMEOUT = 5.0` передаётся аргументом `timeout=` в `httpx.request`.
**Ключ:** `X-API-Key` берётся из окружения и кладётся только в заголовок. В коде нет `print` и журнала, а в текст исключения заголовки не попадают.
