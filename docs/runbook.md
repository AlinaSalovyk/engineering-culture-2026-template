# Runbook

## Як запустити

Локально з `.env` (обов’язково має бути задана змінна `APP_ENV`, наприклад `APP_ENV=local`):

```bash
make run
```

Очікуваний старт у консолі: `Uvicorn running on http://127.0.0.1:8000`.

Контейнер стабільного релізу `v0.1.0`:

```bash
docker run --rm -p 8000:8000 ghcr.io/alinasalovyk/engineering-culture-2026-template:v0.1.0
```

## Як перевірити, що сервіс живий

Швидка перевірка через скрипт (повертає код `0`, якщо `/health` віддає `200`, і ненульовий код при помилці чи таймауті):

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
```

Перевірка стану та лічильників навантаження (`/metrics`):

```bash
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/metrics
```

Очікувана відповідь `/health` для релізу `v0.1.0`:

```json
{"status":"ok","version":"0.1.0"}
```

## Де логи

При локальному запуску сервіс пише структуровані JSON-логи по одному запису на рядок у `stdout` (`access_log=False` у uvicorn; приклад запису в файл: `make run > service.log 2>&1`).

Фільтрація помилок та запитів за полями `level`, `status`, `request_id` і `ts`:

```bash
grep '"level": "error"' service.log
grep '"status": 404' service.log | head -3
```

Для запущеного контейнера:

```bash
docker logs --tail 100 <container_id_or_name>
```

## Як відкотити реліз

Повний розбір інциденту з `v0.1.1` і кроки відновлення описано у [docs/rollback.md](rollback.md).

Команда негайного відкату на стабільний образ `v0.1.0`:

```bash
docker stop <broken_container>
docker run -d --rm -p 8000:8000 ghcr.io/alinasalovyk/engineering-culture-2026-template:v0.1.0
```

Після запуску перевірити `/health` командою з розділу вище (`status: ok`, `version: 0.1.0`).

## Аварія: сервіс віддає 500

Якщо користувачі або моніторинг повідомляють про помилки `500` на частині запитів:

1. Перевірити поточну кількість серверних помилок у `/metrics` та живість базового `/health`:

```bash
curl -s http://127.0.0.1:8000/metrics
python3 tools/healthcheck.py http://127.0.0.1:8000
```

2. Знайти у файлі логів час першої помилки `500`, `request_id` і клас винятку:

```bash
grep '"status": 500' incident.log | head -1
grep -c '"status": 500' incident.log
```

3. Якщо помилка з’явилась після останнього злиття (наприклад, `ZeroDivisionError` у допоміжному модулі статистики), негайно відкотити проблемний коміт окремою гілкою та перевірити відсутність `500` під навантаженням:

```bash
git checkout -b fix/revert-incident && git revert --no-edit <commit_sha>
```
