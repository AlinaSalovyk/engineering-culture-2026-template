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

```bash
curl -s http://127.0.0.1:8000/health
```

Очікувана відповідь для релізу `v0.1.0`:

```json
{"status":"ok","version":"0.1.0"}
```

## Де логи

При локальному запуску `uvicorn` пише логи у стандартний вивід термінала (`stdout`/`stderr`).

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
