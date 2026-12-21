# api-tech-sii-Yarikov-Radnaev

Курс «API-технологии». Группа ДЭ 15-25, профиль sii, тема shop.

- А: Яриков — ПР № 1–3
- Б: Раднаев — ПР № 4–6

Оплата — имитация `fake`. Данные в `data/` выдуманы.

## Запуск на чистой машине (Python 3.12)
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.app.main:app --reload  # http://127.0.0.1:8000/docs
```
## Тесты
```bash
python -m pytest
```
Мок (нужен Node.js): см. `work/pb-03/README.md`.

Ограничение: ключи и роли (401/403, чужой заказ 404) описаны в контракте, в сервисе появятся в ПР № 9.
